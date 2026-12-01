"""
CNN Image Classification Model — OA-Detect Phase 3A
===================================================
TensorFlow/Keras EfficientNetB0 transfer-learning binary classifier
for knee osteoarthritis screening from radiographs:
  Label 0: KL < 2  (Grades 0, 1 — no / doubtful OA)
  Label 1: KL >= 2 (Grades 2, 3, 4 — definite OA)

Supports two-stage training:
  Stage 1: Frozen EfficientNetB0 backbone, train classification head (LR ~1e-3).
  Stage 2: Unfreeze top N backbone layers, fine-tune end-to-end (LR ~1e-5).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

INPUT_SHAPE: tuple[int, int, int] = (224, 224, 3)
DEFAULT_CHECKPOINT_PATH: Path = Path("models/imaging_efficientnet_b0.keras")


# ---------------------------------------------------------------------------
# Compilation Helper
# ---------------------------------------------------------------------------

def _compile_binary_model(
    model: tf.keras.Model,
    learning_rate: float = 1e-3,
) -> tf.keras.Model:
    """Compile a binary classification Keras model with medical metrics."""
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss=tf.keras.losses.BinaryCrossentropy(),
        metrics=[
            tf.keras.metrics.BinaryAccuracy(name="accuracy"),
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
            tf.keras.metrics.AUC(name="auc"),
        ],
    )
    return model


# ---------------------------------------------------------------------------
# Model Definition & Two-Stage Fine-Tuning
# ---------------------------------------------------------------------------

def build_efficientnet_b0(
    input_shape: tuple[int, int, int] = INPUT_SHAPE,
    dropout_rate: float = 0.3,
    weights: str | None = "imagenet",
    freeze_base: bool = True,
    learning_rate: float = 1e-3,
) -> tf.keras.Model:
    """
    Build and compile an EfficientNetB0 binary classifier.

    Note:
        EfficientNetB0 includes built-in rescaling expecting pixel values
        in [0, 255] float32. Do not normalize inputs to [0, 1].

    Args:
        input_shape:   Input image shape, default (224, 224, 3).
        dropout_rate:  Dropout rate before the final sigmoid layer.
        weights:       Pretrained weights ('imagenet' or None for unit tests).
        freeze_base:   If True, freeze the EfficientNetB0 backbone (Stage 1).
        learning_rate: Initial Adam learning rate.

    Returns:
        Compiled tf.keras.Model outputting OA probability in (0, 1).
    """
    inputs = tf.keras.Input(shape=input_shape, name="xray_input")

    base_model = tf.keras.applications.EfficientNetB0(
        include_top=False,
        weights=weights,
        input_tensor=inputs,
    )
    base_model.trainable = not freeze_base

    x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(base_model.output)
    x = tf.keras.layers.Dropout(dropout_rate, name="head_dropout")(x)
    outputs = tf.keras.layers.Dense(
        1, activation="sigmoid", name="oa_probability"
    )(x)

    model = tf.keras.Model(
        inputs=inputs,
        outputs=outputs,
        name="oa_detect_efficientnet_b0",
    )
    return _compile_binary_model(model, learning_rate=learning_rate)


def unfreeze_top_layers(
    model: tf.keras.Model,
    n_layers: int = 30,
    learning_rate: float = 1e-5,
) -> tf.keras.Model:
    """
    Unfreeze the top N layers of the EfficientNetB0 backbone for Stage 2 fine-tuning.

    BatchNormalization layers remain frozen for training stability on medical
    imaging batches.

    Args:
        model:         Model built by ``build_efficientnet_b0``.
        n_layers:      Number of top backbone layers to unfreeze.
        learning_rate: Lower Adam learning rate for fine-tuning (e.g., 1e-5).

    Returns:
        Recompiled tf.keras.Model ready for Stage 2 training.
    """
    # Identify backbone layers (exclude input and classification head layers)
    head_layer_names = {"xray_input", "gap", "head_dropout", "oa_probability"}
    backbone_layers = [
        layer for layer in model.layers if layer.name not in head_layer_names
    ]

    if n_layers <= 0:
        for layer in backbone_layers:
            layer.trainable = False
    else:
        freeze_until = max(0, len(backbone_layers) - n_layers)
        for idx, layer in enumerate(backbone_layers):
            if idx < freeze_until:
                layer.trainable = False
            elif isinstance(layer, tf.keras.layers.BatchNormalization):
                # Keep BatchNorm frozen to preserve ImageNet running statistics
                layer.trainable = False
            else:
                layer.trainable = True

    return _compile_binary_model(model, learning_rate=learning_rate)


# ---------------------------------------------------------------------------
# Training Utilities
# ---------------------------------------------------------------------------

def get_callbacks(
    checkpoint_path: str | Path = DEFAULT_CHECKPOINT_PATH,
    patience: int = 7,
) -> list[tf.keras.callbacks.Callback]:
    """
    Build standard callbacks for Stage 1 / Stage 2 training.

    Monitors ``val_auc`` (max) to save the best model checkpoint and stop early.
    """
    ckpt_path = Path(checkpoint_path)
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)

    return [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(ckpt_path),
            monitor="val_auc",
            mode="max",
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_auc",
            mode="max",
            patience=patience,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_auc",
            mode="max",
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1,
        ),
    ]


def train_stage1(
    model: tf.keras.Model,
    train_ds: tf.data.Dataset,
    val_ds: tf.data.Dataset,
    epochs: int = 15,
    class_weight: dict[int, float] | None = None,
    callbacks: list[tf.keras.callbacks.Callback] | None = None,
) -> tf.keras.callbacks.History:
    """
    Stage 1 training: train the classification head with frozen backbone.
    """
    if callbacks is None:
        callbacks = get_callbacks()

    return model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        class_weight=class_weight,
        callbacks=callbacks,
        verbose=1,
    )


def train_stage2(
    model: tf.keras.Model,
    train_ds: tf.data.Dataset,
    val_ds: tf.data.Dataset,
    n_unfreeze_layers: int = 30,
    learning_rate: float = 1e-5,
    epochs: int = 15,
    class_weight: dict[int, float] | None = None,
    callbacks: list[tf.keras.callbacks.Callback] | None = None,
) -> tf.keras.callbacks.History:
    """
    Stage 2 training: unfreeze top N backbone layers and fine-tune at low LR.
    """
    unfreeze_top_layers(model, n_layers=n_unfreeze_layers, learning_rate=learning_rate)

    if callbacks is None:
        callbacks = get_callbacks()

    return model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs,
        class_weight=class_weight,
        callbacks=callbacks,
        verbose=1,
    )


# ---------------------------------------------------------------------------
# Evaluation & Inference
# ---------------------------------------------------------------------------

def compute_binary_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """
    Compute medical binary classification metrics from true labels and probabilities.

    Returns:
        Dict with accuracy, precision, recall, f1, roc_auc, confusion_matrix,
        threshold, and n_samples.
    """
    y_true_arr = np.asarray(y_true, dtype=int).ravel()
    y_prob_arr = np.asarray(y_prob, dtype=float).ravel()
    y_pred_arr = (y_prob_arr >= threshold).astype(int)

    unique_classes = np.unique(y_true_arr)
    roc_auc = (
        float(roc_auc_score(y_true_arr, y_prob_arr))
        if len(unique_classes) > 1
        else None
    )

    return {
        "accuracy": float(accuracy_score(y_true_arr, y_pred_arr)),
        "precision": float(precision_score(y_true_arr, y_pred_arr, zero_division=0)),
        "recall": float(recall_score(y_true_arr, y_pred_arr, zero_division=0)),
        "f1": float(f1_score(y_true_arr, y_pred_arr, zero_division=0)),
        "roc_auc": roc_auc,
        "confusion_matrix": confusion_matrix(
            y_true_arr, y_pred_arr, labels=[0, 1]
        ).tolist(),
        "threshold": float(threshold),
        "n_samples": int(len(y_true_arr)),
    }


def evaluate_model(
    model: tf.keras.Model,
    test_ds: tf.data.Dataset,
    test_meta_df: pd.DataFrame | None = None,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """
    Evaluate the trained model on a tf.data.Dataset and compute full metrics.

    Args:
        model:        Trained Keras binary classifier.
        test_ds:      Evaluation tf.data.Dataset yielding (images, labels).
        test_meta_df: Optional metadata DataFrame aligned with test_ds order.
                      If provided, returns an ``predictions_df`` entry with
                      predicted probabilities and labels.
        threshold:    Decision threshold for positive class (KL >= 2).

    Returns:
        Metrics dict (and optional ``predictions_df`` if test_meta_df given).
    """
    y_true_batches: list[np.ndarray] = []
    y_prob_batches: list[np.ndarray] = []

    for images, labels in test_ds:
        probs = model.predict(images, verbose=0).ravel()
        y_true_batches.append(labels.numpy().ravel())
        y_prob_batches.append(probs)

    y_true = np.concatenate(y_true_batches)
    y_prob = np.concatenate(y_prob_batches)

    results = compute_binary_metrics(y_true, y_prob, threshold=threshold)

    if test_meta_df is not None:
        pred_df = test_meta_df.copy()
        pred_df["y_prob"] = y_prob
        pred_df["y_pred"] = (y_prob >= threshold).astype(int)
        results["predictions_df"] = pred_df

    return results


def predict(
    model: tf.keras.Model,
    image_array: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """
    Run inference on a single preprocessed image array (shape (224,224,3) or (1,224,224,3)).

    Returns:
        Dict with keys 'probability' (float), 'predicted_label' (int), 'label_name' (str).
    """
    arr = np.asarray(image_array, dtype=np.float32)
    if arr.ndim == 3:
        arr = np.expand_dims(arr, axis=0)

    prob = float(model.predict(arr, verbose=0).ravel()[0])
    pred_label = int(prob >= threshold)
    label_name = "OA Positive (KL >= 2)" if pred_label == 1 else "OA Negative (KL < 2)"

    return {
        "probability": prob,
        "predicted_label": pred_label,
        "label_name": label_name,
    }


def save_model(
    model: tf.keras.Model,
    path: str | Path = DEFAULT_CHECKPOINT_PATH,
) -> None:
    """Save the trained Keras model to disk."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    model.save(out_path)


def load_model(path: str | Path = DEFAULT_CHECKPOINT_PATH) -> tf.keras.Model:
    """Load a saved Keras model from disk."""
    return tf.keras.models.load_model(Path(path))
