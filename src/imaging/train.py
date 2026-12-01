"""
Imaging Training Runner — OA-Detect Phase 3B
=============================================
Executes two-stage transfer learning (EfficientNetB0) on the local OAI
knee X-ray dataset (train / val / test splits strictly; auto_test excluded).

Usage:
    python -m src.imaging.train
"""

from __future__ import annotations

import os

# Suppress noisy TensorFlow/oneDNN startup messages before importing TF
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

# Keep matplotlib and keras caches inside the project .cache directory
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_mpl_dir = os.path.join(_project_root, ".cache", "matplotlib")
_keras_dir = os.path.join(_project_root, ".cache", "keras")
os.makedirs(_mpl_dir, exist_ok=True)
os.makedirs(_keras_dir, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", _mpl_dir)
os.environ.setdefault("KERAS_HOME", _keras_dir)

import argparse
import json
from pathlib import Path
from typing import Any

import tensorflow as tf

from src.imaging.model import (
    DEFAULT_CHECKPOINT_PATH,
    build_efficientnet_b0,
    evaluate_model,
    get_callbacks,
    load_model,
    train_stage1,
    train_stage2,
)
from src.imaging.preprocessing import (
    DATASET_ROOT,
    build_dataset,
    extract_metadata,
    get_class_weights,
)


DEFAULT_METRICS_PATH = Path("models/imaging_metrics.json")
DEFAULT_PREDICTIONS_PATH = Path("models/imaging_test_predictions.csv")


def _get_device_summary() -> dict[str, Any]:
    """Inspect and return available TensorFlow compute devices."""
    gpus = tf.config.list_physical_devices("GPU")
    cpus = tf.config.list_physical_devices("CPU")
    return {
        "accelerator": "GPU" if gpus else "CPU",
        "num_gpus": len(gpus),
        "gpu_names": [g.name for g in gpus],
        "num_cpus": len(cpus),
    }


def _summarize_history(history: tf.keras.callbacks.History) -> dict[str, Any]:
    """Convert Keras History object into a JSON-serializable summary."""
    hist_dict = {
        k: [float(v) for v in vals] for k, vals in history.history.items()
    }
    val_aucs = hist_dict.get("val_auc", [])
    best_epoch = int(max(range(len(val_aucs)), key=lambda i: val_aucs[i])) + 1 if val_aucs else 0
    return {
        "epochs_run": len(next(iter(hist_dict.values()), [])),
        "best_epoch": best_epoch,
        "best_val_auc": float(max(val_aucs)) if val_aucs else None,
        "best_val_accuracy": (
            float(hist_dict["val_accuracy"][best_epoch - 1])
            if best_epoch > 0 and "val_accuracy" in hist_dict
            else None
        ),
        "history": hist_dict,
    }


def run_training(
    dataset_root: Path = DATASET_ROOT,
    batch_size: int = 32,
    stage1_epochs: int = 10,
    stage2_epochs: int = 12,
    stage1_patience: int = 3,
    stage2_patience: int = 4,
    unfreeze_layers: int = 30,
    checkpoint_path: Path = DEFAULT_CHECKPOINT_PATH,
    metrics_path: Path = DEFAULT_METRICS_PATH,
    predictions_path: Path = DEFAULT_PREDICTIONS_PATH,
) -> dict[str, Any]:
    """
    Run full Stage 1 + Stage 2 EfficientNetB0 training and held-out test evaluation.
    """
    tf.keras.utils.set_random_seed(42)

    # 1. Compute device & split counts
    device_info = _get_device_summary()
    print("=" * 70)
    print("  OA-Detect Phase 3B — EfficientNetB0 Binary OA Training")
    print("=" * 70)
    print(f"Compute device : {device_info['accelerator']} "
          f"(GPUs: {device_info['num_gpus']}, CPUs: {device_info['num_cpus']})")
    if device_info["gpu_names"]:
        print(f"GPU devices    : {device_info['gpu_names']}")

    split_counts: dict[str, dict[str, int]] = {}
    meta_by_split = {}
    for split in ("train", "val", "test"):
        meta = extract_metadata(split=split, dataset_root=dataset_root)
        meta_by_split[split] = meta
        n_total = len(meta)
        n_pos = int((meta["binary_label"] == 1).sum())
        n_neg = int((meta["binary_label"] == 0).sum())
        split_counts[split] = {
            "total": n_total,
            "kl_lt_2_neg": n_neg,
            "kl_ge_2_pos": n_pos,
        }
        print(f"Split [{split:5s}] : {n_total:,} images  "
              f"(KL<2: {n_neg:,} | KL>=2: {n_pos:,})")

    class_weight = get_class_weights(split="train", dataset_root=dataset_root)
    print(f"Class weights  : {class_weight}")
    print("=" * 70)

    # 2. Build tf.data pipelines
    train_ds = build_dataset(
        split="train",
        batch_size=batch_size,
        augment=True,
        shuffle=True,
        dataset_root=dataset_root,
    )
    val_ds = build_dataset(
        split="val",
        batch_size=batch_size,
        augment=False,
        shuffle=False,
        dataset_root=dataset_root,
    )
    test_ds = build_dataset(
        split="test",
        batch_size=batch_size,
        augment=False,
        shuffle=False,
        dataset_root=dataset_root,
    )

    # 3. Build model and run Stage 1 (frozen backbone, LR=1e-3)
    print("\n--- Stage 1: Frozen Backbone (LR=1e-3) ---")
    model = build_efficientnet_b0(
        weights="imagenet",
        freeze_base=True,
        learning_rate=1e-3,
    )
    stage1_callbacks = get_callbacks(
        checkpoint_path=checkpoint_path,
        patience=stage1_patience,
    )
    hist1 = train_stage1(
        model,
        train_ds=train_ds,
        val_ds=val_ds,
        epochs=stage1_epochs,
        class_weight=class_weight,
        callbacks=stage1_callbacks,
    )
    stage1_summary = _summarize_history(hist1)
    best_stage1_auc = stage1_summary["best_val_auc"] or 0.0
    print(f"Stage 1 complete — best val_auc: {best_stage1_auc:.4f}")

    # Load best Stage 1 checkpoint before fine-tuning
    if checkpoint_path.exists():
        model = load_model(checkpoint_path)

    # 4. Run Stage 2 (unfreeze top 30 non-BN layers, LR=1e-5)
    print(f"\n--- Stage 2: Fine-Tuning Top {unfreeze_layers} Layers (LR=1e-5) ---")
    stage2_callbacks = get_callbacks(
        checkpoint_path=checkpoint_path,
        patience=stage2_patience,
    )
    # Prevent Stage 2 checkpoint from overwriting a superior Stage 1 checkpoint
    stage2_callbacks[0].best = best_stage1_auc

    hist2 = train_stage2(
        model,
        train_ds=train_ds,
        val_ds=val_ds,
        n_unfreeze_layers=unfreeze_layers,
        learning_rate=1e-5,
        epochs=stage2_epochs,
        class_weight=class_weight,
        callbacks=stage2_callbacks,
    )
    stage2_summary = _summarize_history(hist2)
    print(f"Stage 2 complete — best val_auc: {stage2_summary['best_val_auc']:.4f}")

    # 5. Evaluate best checkpoint once on held-out test split
    print("\n--- Held-Out Test Evaluation ---")
    best_model = load_model(checkpoint_path)
    test_eval = evaluate_model(
        best_model,
        test_ds=test_ds,
        test_meta_df=meta_by_split["test"],
        threshold=0.5,
    )

    predictions_df = test_eval.pop("predictions_df")
    predictions_df = predictions_df.rename(
        columns={"y_prob": "pred_prob", "y_pred": "pred_label"}
    )[
        [
            "participant_id",
            "knee_side",
            "kl_grade",
            "binary_label",
            "pred_prob",
            "pred_label",
        ]
    ]

    predictions_path.parent.mkdir(parents=True, exist_ok=True)
    predictions_df.to_csv(predictions_path, index=False)

    results_payload: dict[str, Any] = {
        "device_info": device_info,
        "dataset_counts": split_counts,
        "class_weight": {str(k): v for k, v in class_weight.items()},
        "checkpoint_path": str(checkpoint_path),
        "stage1": stage1_summary,
        "stage2": stage2_summary,
        "test_metrics": test_eval,
    }

    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(results_payload, f, indent=2)

    print(f"Test samples   : {test_eval['n_samples']:,}")
    print(f"Test Accuracy  : {test_eval['accuracy']:.4f}")
    print(f"Test Precision : {test_eval['precision']:.4f}")
    print(f"Test Recall    : {test_eval['recall']:.4f}")
    print(f"Test F1-Score  : {test_eval['f1']:.4f}")
    print(f"Test ROC-AUC   : {test_eval['roc_auc']:.4f}")
    print(f"Confusion Mat  : {test_eval['confusion_matrix']}")
    print(f"Saved metrics  : {metrics_path}")
    print(f"Saved preds    : {predictions_path}")

    return results_payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train OA-Detect EfficientNetB0 binary OA classifier."
    )
    parser.add_argument("--dataset-root", type=Path, default=DATASET_ROOT)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--stage1-epochs", type=int, default=10)
    parser.add_argument("--stage2-epochs", type=int, default=12)
    parser.add_argument("--checkpoint-path", type=Path, default=DEFAULT_CHECKPOINT_PATH)
    args = parser.parse_args()

    run_training(
        dataset_root=args.dataset_root,
        batch_size=args.batch_size,
        stage1_epochs=args.stage1_epochs,
        stage2_epochs=args.stage2_epochs,
        checkpoint_path=args.checkpoint_path,
    )


if __name__ == "__main__":
    main()
