"""Feature engineering for pothole classification.

Provides create_features() and 1D-LBP helpers used by both
training (notebook) and inference (inference.py).
"""

import numpy as np


def compute_1d_lbp_vectorized(signal, radius=1):
    """Vectorized 1D Local Binary Pattern — same algorithm as original, numpy-fast."""
    signal = np.asarray(signal, dtype=np.float64)
    n = len(signal) - 2 * radius
    if n <= 0:
        return np.zeros(len(signal), dtype=np.int32)
    center = signal[radius : radius + n]
    binary_pattern = np.zeros(n, dtype=np.int32)
    for j in range(1, radius + 1):
        left = signal[radius - j : radius - j + n]
        binary_pattern |= (left >= center).astype(np.int32) << (j - 1)
        right = signal[radius + j : radius + j + n]
        binary_pattern |= (right >= center).astype(np.int32) << (j - 1 + radius)
    result = np.zeros(len(signal), dtype=np.int32)
    result[radius : radius + n] = binary_pattern
    return result


def lbp_rolling_histogram(lbp_codes, window=50, bins=8, max_val=4):
    """Compute rolling histogram of LBP codes using cumulative sums."""
    n = len(lbp_codes)
    hist_features = np.zeros((n, bins), dtype=np.float32)
    bin_edges = np.linspace(0, max_val, bins + 1)
    bin_indices = np.clip(np.digitize(lbp_codes, bin_edges) - 1, 0, bins - 1)
    one_hot = np.zeros((n, bins), dtype=np.float32)
    one_hot[np.arange(n), bin_indices] = 1.0
    cumsum = np.cumsum(one_hot, axis=0)
    for i in range(window - 1, n):
        start = i - window + 1
        window_sum = cumsum[i] - (cumsum[start - 1] if start > 0 else 0)
        total = window_sum.sum()
        hist_features[i] = window_sum / (total + 1e-7)
    return hist_features


def create_features(df):
    """Feature engineering matching the original ILSTM+LBP notebook."""
    feat = df.copy()
    window = 50

    # Magnitude
    feat["accel_magnitude"] = np.sqrt(
        df["accelerometerX"] ** 2
        + df["accelerometerY"] ** 2
        + df["accelerometerZ"] ** 2
    )
    feat["gyro_magnitude"] = np.sqrt(
        df["gyroX"] ** 2 + df["gyroY"] ** 2 + df["gyroZ"] ** 2
    )

    # Jerk
    for col in ["accelerometerX", "accelerometerY", "accelerometerZ"]:
        feat[f"accel_jerk_{col[-1].lower()}"] = df[col].diff()
    feat["accel_jerk_magnitude"] = feat["accel_magnitude"].diff()
    feat["gyro_jerk_magnitude"] = feat["gyro_magnitude"].diff()

    # Rolling stats
    for col in [
        "accelerometerX",
        "accelerometerY",
        "accelerometerZ",
        "gyroX",
        "gyroY",
        "gyroZ",
    ]:
        feat[f"{col}_rolling_mean"] = df[col].rolling(window).mean()
        feat[f"{col}_rolling_std"] = df[col].rolling(window).std()
        feat[f"{col}_rolling_max"] = df[col].rolling(window).max()
        feat[f"{col}_rolling_min"] = df[col].rolling(window).min()
    feat["accel_rolling_std"] = feat["accel_magnitude"].rolling(window).std()
    feat["gyro_rolling_std"] = feat["gyro_magnitude"].rolling(window).std()

    # Speed-normalized + combined
    feat["speed_norm_accel"] = feat["accel_magnitude"] / (df["speed"] + 0.1)
    feat["speed_norm_z"] = np.abs(df["accelerometerZ"]) / (df["speed"] + 0.1)
    feat["impact_score"] = feat["accel_magnitude"] * feat["gyro_magnitude"]
    feat["z_gyro_combo"] = np.abs(df["accelerometerZ"]) * feat["gyro_magnitude"]
    feat["accel_energy"] = (
        (
            df["accelerometerX"] ** 2
            + df["accelerometerY"] ** 2
            + df["accelerometerZ"] ** 2
        )
        .rolling(window)
        .sum()
    )

    # 1D-LBP features (vectorized)
    lbp_signals = [
        "accelerometerX",
        "accelerometerY",
        "accelerometerZ",
        "gyroX",
        "gyroY",
        "gyroZ",
        "accel_magnitude",
    ]
    for sig in lbp_signals:
        lbp_codes = compute_1d_lbp_vectorized(feat[sig].values, radius=1)
        hist = lbp_rolling_histogram(lbp_codes, window=window, bins=8, max_val=4)
        for b in range(8):
            feat[f"{sig}_lbp_bin_{b}"] = hist[:, b]

    feat = feat.bfill().ffill()
    return feat
