"""
X-ray Image Preprocessing — OA-Detect Phase 3A
================================================
Builds a tf.data.Dataset pipeline for binary KL grading:
  KL Grade 0, 1  → binary label 0  (no / doubtful OA)
  KL Grade 2, 3, 4 → binary label 1  (definite OA)

Dataset layout expected at DATASET_ROOT:
  <split>/
    0/  1/  2/  3/  4/   ← KL-grade subfolders containing .png files

IMPORTANT — Pixel value range:
  Images stay in [0, 255] float32.  EfficientNetB0 (and all
  tf.keras.applications models) include built-in rescaling layers
  that expect [0, 255] input.  Do NOT divide by 255.0 here.

Author: OA-Detect Phase 3A
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DATASET_ROOT: Path = Path(r"C:\Dataset")

# Mapping from KL-grade folder name to binary label
KL_TO_BINARY: dict[str, int] = {
    "0": 0, "1": 0,          # KL < 2 → negative
    "2": 1, "3": 1, "4": 1,  # KL >= 2 → positive
}

VALID_SPLITS: tuple[str, ...] = ("train", "val", "test")

TARGET_SIZE: tuple[int, int] = (224, 224)
INPUT_SHAPE: tuple[int, int, int] = (224, 224, 3)

# Filename pattern for OAI images: 7-digit ID + L or R + optional extension
_OAI_PATTERN = re.compile(r"^(\d{7})([LR])$")

# ---------------------------------------------------------------------------
# Augmentation layers (training only)
# ---------------------------------------------------------------------------
# Applied inside the tf.data pipeline so they run on CPU and are
# only active when augment=True (i.e., the train split).
# Medical safety constraints:
#   - Rotation limited to ±10° (0.028 of a full turn) — preserves anatomy
#   - Horizontal flip only — vertical flip would invert the knee orientation
#   - Modest zoom/translation — avoids cropping out clinically important areas
#   - NO brightness/contrast distortion — could mimic or hide pathology

_AUGMENTATION = tf.keras.Sequential(
    [
        tf.keras.layers.RandomRotation(factor=0.028, fill_mode="nearest"),
        tf.keras.layers.RandomZoom(height_factor=0.10, fill_mode="nearest"),
        tf.keras.layers.RandomTranslation(
            height_factor=0.10, width_factor=0.10, fill_mode="nearest"
        ),
        tf.keras.layers.RandomFlip(mode="horizontal"),
    ],
    name="augmentation",
)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _collect_paths_and_labels(split_dir: Path) -> tuple[list[str], list[int]]:
    """
    Walk the split directory, collect image paths and binary labels.

    Args:
        split_dir: Path to a split folder (e.g., C:/Dataset/train).

    Returns:
        (file_paths, binary_labels) where both lists are parallel.

    Raises:
        FileNotFoundError: If split_dir does not exist.
        ValueError: If no recognised KL-grade subfolders are found.
    """
    if not split_dir.exists():
        raise FileNotFoundError(f"Split directory not found: {split_dir}")

    file_paths: list[str] = []
    binary_labels: list[int] = []

    for grade_folder in sorted(split_dir.iterdir()):
        if not grade_folder.is_dir():
            continue
        grade_name = grade_folder.name
        if grade_name not in KL_TO_BINARY:
            continue
        label = KL_TO_BINARY[grade_name]
        for img_path in sorted(grade_folder.iterdir()):
            if img_path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
                file_paths.append(str(img_path))
                binary_labels.append(label)

    if not file_paths:
        raise ValueError(
            f"No images found in {split_dir}. "
            "Expected subfolders named 0–4 containing .png files."
        )

    return file_paths, binary_labels


def _load_and_prepare(filepath: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
    """
    TF-graph-compatible function: load PNG → grayscale → RGB → float32 [0,255].

    Args:
        filepath: Scalar string tensor — path to a .png file.
        label: Scalar int32 tensor — binary label (0 or 1).

    Returns:
        (image tensor shape [224,224,3] float32 in [0,255], label tensor).
    """
    # Read raw bytes and decode as grayscale (1 channel)
    raw = tf.io.read_file(filepath)
    image = tf.image.decode_png(raw, channels=1)                # [H, W, 1] uint8

    # Convert to float32 — stays in [0, 255]; EfficientNetB0 rescales internally
    image = tf.cast(image, tf.float32)                          # [H, W, 1] float32

    # Grayscale → RGB by repeating the single channel 3 times
    image = tf.image.grayscale_to_rgb(image)                   # [H, W, 3] float32

    # Resize to target size (images are already 224×224 but resize is idempotent)
    image = tf.image.resize(image, TARGET_SIZE)                # [224, 224, 3] float32

    return image, tf.cast(label, tf.int32)


def _apply_augmentation(image: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
    """Apply the augmentation pipeline to a single (image, label) pair."""
    # training=True tells any BatchNorm/Dropout inside augmentation layers
    # to behave in training mode; irrelevant here but correct practice.
    image = _AUGMENTATION(tf.expand_dims(image, 0), training=True)
    image = tf.squeeze(image, 0)
    return image, label


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_dataset(
    split: str,
    batch_size: int = 32,
    augment: bool = False,
    shuffle: bool = False,
    dataset_root: Path | str | None = None,
) -> tf.data.Dataset:
    """
    Build a tf.data.Dataset for one split of the OAI knee X-ray dataset.

    The dataset yields ``(image, label)`` batches where:
      - ``image`` has shape ``(batch_size, 224, 224, 3)``, dtype ``float32``,
        pixel values in ``[0, 255]``.
      - ``label`` has shape ``(batch_size,)``, dtype ``int32``, values 0 or 1.

    Args:
        split:        One of ``"train"``, ``"val"``, ``"test"``.
        batch_size:   Number of images per batch. Default 32.
        augment:      If True, apply medically safe augmentation.
                      Should only be True for the training split.
        shuffle:      If True, shuffle the file list before batching.
        dataset_root: Override the default DATASET_ROOT constant.
                      Useful for unit tests that point to a temp directory.

    Returns:
        tf.data.Dataset of ``(image, label)`` batches.

    Raises:
        ValueError:       If ``split`` is not one of the valid splits.
        FileNotFoundError: If the split directory does not exist.
    """
    if split not in VALID_SPLITS:
        raise ValueError(
            f"Invalid split '{split}'. Must be one of {VALID_SPLITS}."
        )

    root = Path(dataset_root) if dataset_root is not None else DATASET_ROOT
    split_dir = root / split

    file_paths, binary_labels = _collect_paths_and_labels(split_dir)

    # Build path + label tensors
    path_ds = tf.data.Dataset.from_tensor_slices(
        (file_paths, binary_labels)
    )

    if shuffle:
        path_ds = path_ds.shuffle(
            buffer_size=len(file_paths), reshuffle_each_iteration=True, seed=42
        )

    # Load and prepare images in parallel
    dataset = path_ds.map(
        _load_and_prepare,
        num_parallel_calls=tf.data.AUTOTUNE,
    )

    # Augmentation — training split only
    if augment:
        dataset = dataset.map(
            _apply_augmentation,
            num_parallel_calls=tf.data.AUTOTUNE,
        )

    dataset = (
        dataset
        .batch(batch_size, drop_remainder=False)
        .prefetch(tf.data.AUTOTUNE)
    )

    return dataset


def extract_metadata(
    split: str,
    dataset_root: Path | str | None = None,
) -> pd.DataFrame:
    """
    Build a DataFrame of file-level metadata for a split.

    Extracts participant ID and knee side from OAI filenames
    (pattern: ``<7-digit ID><L|R>.png``, e.g. ``9003175L.png``).

    Args:
        split:        One of ``"train"``, ``"val"``, ``"test"``.
        dataset_root: Override the default DATASET_ROOT constant.

    Returns:
        DataFrame with columns:
            filepath, participant_id, knee_side, kl_grade, binary_label

        ``participant_id`` and ``knee_side`` are ``None`` for files whose
        names do not match the OAI standard pattern.
    """
    if split not in VALID_SPLITS:
        raise ValueError(f"Invalid split '{split}'.")

    root = Path(dataset_root) if dataset_root is not None else DATASET_ROOT
    split_dir = root / split

    rows = []
    for grade_folder in sorted(split_dir.iterdir()):
        if not grade_folder.is_dir() or grade_folder.name not in KL_TO_BINARY:
            continue
        grade = grade_folder.name
        label = KL_TO_BINARY[grade]
        for img_path in sorted(grade_folder.iterdir()):
            if img_path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                continue
            stem = img_path.stem
            match = _OAI_PATTERN.match(stem)
            pid = match.group(1) if match else None
            side = match.group(2) if match else None
            rows.append(
                {
                    "filepath": str(img_path),
                    "participant_id": pid,
                    "knee_side": side,
                    "kl_grade": int(grade),
                    "binary_label": label,
                }
            )

    return pd.DataFrame(rows)


def get_class_weights(split: str = "train", dataset_root: Path | str | None = None) -> dict[int, float]:
    """
    Compute inverse-frequency class weights for the binary classification task.

    Useful for weighted loss to handle the KL-grade imbalance
    (Grade 4 represents only ~3% of images).

    Args:
        split:        Split to compute weights from (should be ``"train"``).
        dataset_root: Override the default DATASET_ROOT constant.

    Returns:
        Dict ``{0: weight_neg, 1: weight_pos}`` where weights are inversely
        proportional to class frequency and normalised so they sum to 2.0.
    """
    root = Path(dataset_root) if dataset_root is not None else DATASET_ROOT
    _, labels = _collect_paths_and_labels(root / split)
    labels_arr = np.array(labels)
    n_total = len(labels_arr)
    n_neg = int((labels_arr == 0).sum())
    n_pos = int((labels_arr == 1).sum())
    # Inverse frequency, normalised to sum=2
    w_neg = n_total / (2.0 * n_neg) if n_neg > 0 else 1.0
    w_pos = n_total / (2.0 * n_pos) if n_pos > 0 else 1.0
    return {0: round(w_neg, 4), 1: round(w_pos, 4)}
