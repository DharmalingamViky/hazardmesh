"""Pothole inference engine.

Loads trained ILSTM + 1D-LBP model and predicts potholes from raw sensor data.
Returns DataFrame with latitude, longitude, and pothole probability.

Usage:
    engine = PotholeInferenceEngine("ml_training/notebooks/artifacts")
    results = engine.predict("path/to/sensor_data.csv", min_probability=0.5)
"""

import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from ml_training.features import create_features
from ml_training.model import ILSTMPotholeClassifier

REQUIRED_COLUMNS = [
    "timestamp",
    "latitude",
    "longitude",
    "speed",
    "accelerometerX",
    "accelerometerY",
    "accelerometerZ",
    "gyroX",
    "gyroY",
    "gyroZ",
]


class PotholeInferenceEngine:
    """Load trained model and predict potholes from raw sensor data."""

    def __init__(self, artifacts_dir: str | Path):
        artifacts_dir = Path(artifacts_dir)

        # Load config
        with open(artifacts_dir / "model_config.json") as f:
            self.config = json.load(f)

        # Load scaler
        with open(artifacts_dir / "scaler.pkl", "rb") as f:
            self.scaler = pickle.load(f)

        # Device
        self.device = torch.device(
            "mps"
            if torch.backends.mps.is_available()
            else "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        # Load model
        self.model = ILSTMPotholeClassifier(
            n_features=self.config["n_features"],
            n_classes=self.config["n_classes"],
        )
        state_dict = torch.load(
            artifacts_dir / "pothole_clf.pt",
            map_location=self.device,
            weights_only=True,
        )
        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

    def predict(
        self,
        sensor_data: str | Path | pd.DataFrame,
        min_probability: float = 0.5,
    ) -> pd.DataFrame:
        """Predict potholes from raw sensor data.

        Args:
            sensor_data: CSV path or DataFrame with required sensor columns.
            min_probability: Minimum pothole probability to include in results.

        Returns:
            DataFrame with columns: latitude, longitude, pothole_probability, label
        """
        # Load data
        if isinstance(sensor_data, (str, Path)):
            df = pd.read_csv(sensor_data)
        else:
            df = sensor_data.copy()

        # Validate columns
        missing = set(REQUIRED_COLUMNS) - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        seq_len = self.config["sequence_length"]
        if len(df) <= seq_len:
            raise ValueError(f"Need >{seq_len} rows for inference, got {len(df)}")

        # Feature engineering
        df_features = create_features(df)

        # Extract features and metadata
        feature_cols = self.config["feature_columns"]
        meta_cols = self.config["meta_columns"]
        X = df_features[feature_cols].values
        meta = df_features[meta_cols].values

        # Scale
        X_scaled = self.scaler.transform(X)

        # Create sequences (sliding window)
        n = len(X_scaled) - seq_len
        X_seq = (
            np.lib.stride_tricks.sliding_window_view(
                X_scaled, (seq_len, X_scaled.shape[1])
            )
            .squeeze(1)[:n]
            .copy()
        )
        meta_seq = meta[seq_len:]

        # Predict
        X_tensor = torch.tensor(X_seq, dtype=torch.float32).to(self.device)
        with torch.no_grad():
            outputs = self.model(X_tensor)
            logits = outputs["logits"]
            probs = torch.softmax(logits, dim=-1).cpu().numpy()

        pothole_probs = probs[:, 1]
        labels = np.where(pothole_probs >= min_probability, "pothole", "normal_road")

        # Build results DataFrame
        results = pd.DataFrame(
            {
                "latitude": meta_seq[:, 0],
                "longitude": meta_seq[:, 1],
                "pothole_probability": pothole_probs,
                "label": labels,
            }
        )

        return results

    def predict_single(
        self,
        buffer_df: pd.DataFrame,
        min_probability: float = 0.5,
    ) -> dict | None:
        """Predict for the most recent window in a streaming buffer.

        Args:
            buffer_df: Time-ordered DataFrame with REQUIRED_COLUMNS.
                Must contain enough rows for features to converge (>= ~150 rows
                recommended; rolling window=50 + sequence length=50).
            min_probability: Threshold below which None is returned.

        Returns:
            dict with keys {latitude, longitude, pothole_probability, label}
            for the most recent sequence, or None if buffer is too small or
            probability is below threshold.
        """
        seq_len = self.config["sequence_length"]
        if len(buffer_df) <= seq_len:
            return None

        missing = set(REQUIRED_COLUMNS) - set(buffer_df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        df_features = create_features(buffer_df)
        feature_cols = self.config["feature_columns"]
        meta_cols = self.config["meta_columns"]

        # Only score the last window — take last seq_len rows of features
        X_last = df_features[feature_cols].values[-seq_len:]
        meta_last = df_features[meta_cols].values[-1]

        X_scaled = self.scaler.transform(X_last)
        X_tensor = torch.tensor(X_scaled, dtype=torch.float32).unsqueeze(0).to(self.device)

        with torch.no_grad():
            outputs = self.model(X_tensor)
            probs = torch.softmax(outputs["logits"], dim=-1).cpu().numpy()[0]

        pothole_prob = float(probs[1])
        if pothole_prob < min_probability:
            return None

        return {
            "latitude": float(meta_last[0]),
            "longitude": float(meta_last[1]),
            "pothole_probability": pothole_prob,
            "label": "pothole",
        }


if __name__ == "__main__":
    import json
    import sys

    artifacts = Path(__file__).parent / "notebooks" / "artifacts"
    csv_path = (
        sys.argv[1]
        if len(sys.argv) > 1
        else Path(__file__).parent
        / "data"
        / "pothole-clf"
        / "Pothole"
        / "trip1_sensors.csv"
    )

    engine = PotholeInferenceEngine(artifacts)
    results = engine.predict(csv_path, min_probability=0.5)

    potholes = results[results["label"] == "pothole"]
    output = {
        "total_predictions": len(results),
        "potholes_detected": len(potholes),
        "detections": potholes.to_dict(orient="records"),
    }
    print(json.dumps(output, indent=2))
