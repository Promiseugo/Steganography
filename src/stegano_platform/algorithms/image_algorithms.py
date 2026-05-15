from __future__ import annotations

import random
from typing import Any

import numpy as np
from PIL import Image

from .base import StegoAlgorithmPlugin


class LSBImageStego(StegoAlgorithmPlugin):
    name = "lsb"
    carrier_type = "image"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        image = carrier.image.convert("RGB")
        array = np.array(image)
        bits = "".join(f"{byte:08b}" for byte in payload)
        max_capacity = array.size
        if len(bits) > max_capacity:
            raise ValueError("Payload exceeds carrier capacity")
        flat = array.flatten()
        for i, bit in enumerate(bits):
            flat[i] = (flat[i] & ~1) | int(bit)
        array = flat.reshape(array.shape)
        carrier.image = Image.fromarray(array.astype(np.uint8))
        return carrier

    def extract(self, carrier: Any, length: int, **kwargs: Any) -> bytes:
        array = np.array(carrier.image.convert("RGB")).flatten()
        bits = [str(int(value & 1)) for value in array[: length * 8]]
        return bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8))


class AdaptiveLSBStego(LSBImageStego):
    name = "adaptive_lsb"
    carrier_type = "image"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        image = carrier.image.convert("RGB")
        array = np.array(image)
        flat = array.flatten()
        entropy = np.std(flat)
        positions = list(range(flat.size))
        random.seed(kwargs.get("seed", 0))
        noisy_positions = sorted(positions, key=lambda idx: abs(flat[idx] - 128), reverse=True)
        bits = "".join(f"{byte:08b}" for byte in payload)
        for i, bit in enumerate(bits):
            pos = noisy_positions[i]
            flat[pos] = (flat[pos] & ~1) | int(bit)
        array = flat.reshape(array.shape)
        carrier.image = Image.fromarray(array.astype(np.uint8))
        return carrier


class DCTImageStego(StegoAlgorithmPlugin):
    name = "dct"
    carrier_type = "image"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        image = carrier.image.convert("YCbCr")
        ycbcr = np.array(image, dtype=np.float32)
        y = ycbcr[:, :, 0]
        h, w = y.shape
        bits = "".join(f"{byte:08b}" for byte in payload)
        for idx, bit in enumerate(bits):
            i = (idx // w) % h
            j = idx % w
            y[i, j] = round(y[i, j]) & ~1 | int(bit)
        ycbcr[:, :, 0] = y
        carrier.image = Image.fromarray(np.clip(ycbcr, 0, 255).astype(np.uint8), mode="YCbCr").convert("RGB")
        return carrier

    def extract(self, carrier: Any, length: int, **kwargs: Any) -> bytes:
        image = carrier.image.convert("YCbCr")
        y = np.array(image)[:, :, 0].flatten()
        bits = [str(int(int(value) & 1)) for value in y[: length * 8]]
        return bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8))
