from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from PIL import Image
import numpy as np


SupportedImageFormats = Literal["PNG", "BMP", "TIFF", "WEBP", "JPEG"]


@dataclass
class ImageCarrier:
    path: Path
    image: Image.Image
    mode: str

    @classmethod
    def load(cls, path: Path) -> "ImageCarrier":
        image = Image.open(path)
        image.load()
        return cls(path=path, image=image.convert("RGBA") if image.mode in ["P", "LA"] else image.convert("RGB"), mode=image.mode)

    @classmethod
    def validate(cls, path: Path) -> bool:
        supported = {"PNG", "BMP", "TIFF", "WEBP", "JPEG", "JPG"}
        return path.suffix.replace(".", "").upper() in supported

    def save(self, output: Path, format: SupportedImageFormats | None = None) -> None:
        output_format = format or self.path.suffix.replace(".", "").upper()
        self.image.save(output, format=output_format)

    def to_array(self) -> np.ndarray:
        return np.array(self.image)

    @classmethod
    def from_array(cls, array: np.ndarray, path: Path) -> "ImageCarrier":
        image = Image.fromarray(array.astype(np.uint8))
        return cls(path=path, image=image, mode=image.mode)
