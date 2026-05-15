from __future__ import annotations

import numpy as np
from skimage.metrics import structural_similarity as ssim


def compute_entropy(data: np.ndarray) -> float:
    counts, _ = np.histogram(data.flatten(), bins=256, range=(0, 255))
    total = float(np.sum(counts))
    if total == 0:
        return 0.0
    probabilities = counts[counts > 0] / total
    if probabilities.size == 0:
        return 0.0
    return -float(np.sum(probabilities * np.log2(probabilities)))


def compute_mse(actual: np.ndarray, reference: np.ndarray) -> float:
    actual = actual.astype(np.float64)
    reference = reference.astype(np.float64)
    return float(np.mean((actual - reference) ** 2))


def compute_psnr(actual: np.ndarray, reference: np.ndarray) -> float:
    mse = compute_mse(actual, reference)
    if mse == 0:
        return float("inf")
    max_val = float(np.max(reference))
    return 20 * float(np.log10(max_val / np.sqrt(mse)))


def compute_ssim(actual: np.ndarray, reference: np.ndarray) -> float:
    if actual.ndim == 3 and actual.shape[2] == 3:
        actual = np.dot(actual[..., :3], [0.2989, 0.5870, 0.1140])
        reference = np.dot(reference[..., :3], [0.2989, 0.5870, 0.1140])
    return float(ssim(actual, reference, data_range=reference.max() - reference.min()))
