import numpy as np
from PIL import Image

from stegano_platform.analysis.forensic import analyze_image
from stegano_platform.analysis.metrics import compute_entropy


def test_compute_entropy_simple() -> None:
    data = np.zeros((16, 16), dtype=np.uint8)
    assert compute_entropy(data) == 0.0


def test_analyze_image_creates_summary(tmp_path) -> None:
    path = tmp_path / "image.png"
    image = Image.new("RGB", (8, 8), color="white")
    image.save(path)
    report = analyze_image(path)
    assert "entropy" in report.summary
    assert report.summary["entropy"] >= 0.0
