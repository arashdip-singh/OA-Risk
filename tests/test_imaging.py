"""
Unit tests for the imaging pipeline — OA-Detect Phase 3A.

All tests run on CPU with tiny synthetic PNGs / tensors and ``weights=None``
so pytest completes quickly without GPU or external dataset dependencies.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from PIL import Image


@pytest.fixture()
def synthetic_dataset_dir(tmp_path: Path) -> Path:
    """Create a minimal synthetic OAI-style dataset directory in tmp_path."""
    train_dir = tmp_path / "train"
    # Create KL grade folders 0..4 with one grayscale PNG each
    samples = {
        "0": "9001001L.png",
        "1": "9001002R.png",
        "2": "9001003L.png",
        "3": "9001004R.png",
        "4": "9001005L.png",
    }
    for grade, fname in samples.items():
        grade_dir = train_dir / grade
        grade_dir.mkdir(parents=True, exist_ok=True)
        # Pixel intensity 200 ensures [0, 255] scaling check is unambiguous
        arr = np.full((64, 64), 200, dtype=np.uint8)
        Image.fromarray(arr, mode="L").save(grade_dir / fname)

    return tmp_path


class TestImagingPreprocessing:
    """Tests for src/imaging/preprocessing.py"""

    def test_kl_to_binary_mapping(self):
        """KL < 2 maps to 0 and KL >= 2 maps to 1."""
        from src.imaging.preprocessing import KL_TO_BINARY

        assert KL_TO_BINARY["0"] == 0
        assert KL_TO_BINARY["1"] == 0
        assert KL_TO_BINARY["2"] == 1
        assert KL_TO_BINARY["3"] == 1
        assert KL_TO_BINARY["4"] == 1

    def test_build_dataset_shapes_and_pixel_range(self, synthetic_dataset_dir: Path):
        """Verify 224x224x3 float32 output in [0, 255] (not normalized to [0, 1])."""
        from src.imaging.preprocessing import build_dataset

        ds = build_dataset(
            split="train",
            batch_size=5,
            augment=False,
            shuffle=False,
            dataset_root=synthetic_dataset_dir,
        )
        images, labels = next(iter(ds))

        assert images.shape == (5, 224, 224, 3)
        assert images.dtype.name == "float32"
        # Input PNG had pixel value 200; must remain in [0, 255], not [0, 1]
        assert float(images.numpy().max()) > 100.0
        assert float(images.numpy().max()) <= 255.0
        assert float(images.numpy().min()) >= 0.0

        # Sorted grades 0,1 -> 0 and 2,3,4 -> 1
        assert labels.numpy().tolist() == [0, 0, 1, 1, 1]

    def test_build_dataset_with_augmentation(self, synthetic_dataset_dir: Path):
        """Verify medically safe augmentation runs without error on train split."""
        from src.imaging.preprocessing import build_dataset

        ds = build_dataset(
            split="train",
            batch_size=2,
            augment=True,
            shuffle=False,
            dataset_root=synthetic_dataset_dir,
        )
        images, labels = next(iter(ds))
        assert images.shape == (2, 224, 224, 3)
        assert labels.shape == (2,)

    def test_invalid_split_raises_value_error(self, synthetic_dataset_dir: Path):
        """Reject invalid splits such as auto_test."""
        from src.imaging.preprocessing import build_dataset

        with pytest.raises(ValueError):
            build_dataset(split="auto_test", dataset_root=synthetic_dataset_dir)

    def test_extract_metadata(self, synthetic_dataset_dir: Path):
        """Verify participant_id and knee_side extraction from filenames."""
        from src.imaging.preprocessing import extract_metadata

        df = extract_metadata(split="train", dataset_root=synthetic_dataset_dir)
        assert len(df) == 5
        assert list(df.columns) == [
            "filepath",
            "participant_id",
            "knee_side",
            "kl_grade",
            "binary_label",
        ]
        assert df.iloc[0]["participant_id"] == "9001001"
        assert df.iloc[0]["knee_side"] == "L"
        assert df.iloc[0]["kl_grade"] == 0
        assert df.iloc[0]["binary_label"] == 0
        assert df.iloc[3]["participant_id"] == "9001004"
        assert df.iloc[3]["knee_side"] == "R"
        assert df.iloc[3]["binary_label"] == 1

    def test_get_class_weights(self, synthetic_dataset_dir: Path):
        """Verify inverse-frequency class weights calculation."""
        from src.imaging.preprocessing import get_class_weights

        weights = get_class_weights(split="train", dataset_root=synthetic_dataset_dir)
        # 2 neg, 3 pos -> total 5 -> w0 = 5/(2*2)=1.25, w1 = 5/(2*3)=0.8333
        assert set(weights.keys()) == {0, 1}
        assert weights[0] == pytest.approx(1.25, abs=1e-3)
        assert weights[1] == pytest.approx(0.8333, abs=1e-3)


class TestImagingModel:
    """Tests for src/imaging/model.py"""

    def test_build_efficientnet_b0_frozen(self):
        """Build EfficientNetB0 with weights=None and verify output shape & frozen base."""
        from src.imaging.model import build_efficientnet_b0

        model = build_efficientnet_b0(weights=None, freeze_base=True)
        assert model.input_shape == (None, 224, 224, 3)
        assert model.output_shape == (None, 1)

        # Only head Dense layer should be trainable
        trainable_names = [l.name for l in model.layers if l.trainable]
        assert "oa_probability" in trainable_names
        assert len(trainable_names) <= 3  # gap / head_dropout / oa_probability

    def test_unfreeze_top_layers_keeps_bn_frozen(self):
        """Stage 2 unfreezing should unfreeze top layers except BatchNormalization."""
        import tensorflow as tf
        from src.imaging.model import build_efficientnet_b0, unfreeze_top_layers

        model = build_efficientnet_b0(weights=None, freeze_base=True)
        unfreeze_top_layers(model, n_layers=15, learning_rate=1e-5)

        bn_trainable = [
            l.name
            for l in model.layers
            if isinstance(l, tf.keras.layers.BatchNormalization) and l.trainable
        ]
        assert bn_trainable == []

        non_head_trainable = [
            l.name
            for l in model.layers
            if l.trainable and l.name not in {"gap", "head_dropout", "oa_probability"}
        ]
        assert len(non_head_trainable) > 0

    def test_predict_single_image(self):
        """Run single-image inference on synthetic [0, 255] array."""
        from src.imaging.model import build_efficientnet_b0, predict

        model = build_efficientnet_b0(weights=None, freeze_base=True)
        dummy_img = np.full((224, 224, 3), 128.0, dtype=np.float32)
        result = predict(model, dummy_img)

        assert 0.0 <= result["probability"] <= 1.0
        assert result["predicted_label"] in (0, 1)
        assert isinstance(result["label_name"], str)

    def test_compute_binary_metrics(self):
        """Verify medical binary metric calculations."""
        from src.imaging.model import compute_binary_metrics

        y_true = np.array([0, 0, 1, 1])
        y_prob = np.array([0.1, 0.4, 0.6, 0.9])
        metrics = compute_binary_metrics(y_true, y_prob, threshold=0.5)

        assert metrics["accuracy"] == pytest.approx(1.0)
        assert metrics["precision"] == pytest.approx(1.0)
        assert metrics["recall"] == pytest.approx(1.0)
        assert metrics["f1"] == pytest.approx(1.0)
        assert metrics["roc_auc"] == pytest.approx(1.0)
        assert metrics["confusion_matrix"] == [[2, 0], [0, 2]]
        assert metrics["n_samples"] == 4
