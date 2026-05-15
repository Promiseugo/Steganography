from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .metrics import compute_entropy, compute_mse, compute_psnr, compute_ssim


@dataclass
class ForensicReport:
    summary: dict[str, Any]
    heatmap: list[list[float]] | None = None

    def to_json(self, output: Path) -> None:
        with output.open("w", encoding="utf-8") as handle:
            json.dump(self.summary, handle, indent=2)


def histogram_analysis(image: Image.Image) -> dict[str, int]:
    histogram = image.convert("L").histogram()
    return {str(i): count for i, count in enumerate(histogram)}


def bit_plane_analysis(image: Image.Image) -> dict[str, int]:
    data = np.array(image.convert("L"), dtype=np.uint8)
    planes = {}
    for bit in range(8):
        plane = ((data >> bit) & 1) * 255
        planes[f"bit_{bit}"] = int(np.sum(plane > 0))
    return planes


def analyze_image(image_path: Path, reference_path: Path | None = None) -> ForensicReport:
    image = Image.open(image_path)
    summary: dict[str, Any] = {
        "path": str(image_path),
        "entropy": compute_entropy(np.array(image.convert("L"))),
        "histogram": histogram_analysis(image),
        "bit_plane": bit_plane_analysis(image),
    }
    if reference_path:
        ref = Image.open(reference_path)
        summary.update(
            {
                "mse": compute_mse(np.array(image), np.array(ref)),
                "psnr": compute_psnr(np.array(image), np.array(ref)),
                "ssim": compute_ssim(np.array(image), np.array(ref)),
            }
        )
    return ForensicReport(summary=summary)
