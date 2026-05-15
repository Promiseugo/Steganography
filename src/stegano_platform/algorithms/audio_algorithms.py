from __future__ import annotations

import numpy as np
from typing import Any

from .base import StegoAlgorithmPlugin


class LSBWavStego(StegoAlgorithmPlugin):
    name = "audio_lsb"
    carrier_type = "audio"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        samples = carrier.samples.flatten()
        bits = "".join(f"{byte:08b}" for byte in payload)
        if len(bits) > samples.size:
            raise ValueError("Payload exceeds audio capacity")
        for i, bit in enumerate(bits):
            samples[i] = (samples[i] & ~1) | int(bit)
        carrier.samples = samples.reshape(carrier.samples.shape)
        return carrier

    def extract(self, carrier: Any, length: int, **kwargs: Any) -> bytes:
        samples = carrier.samples.flatten()
        bits = [str(int(sample & 1)) for sample in samples[: length * 8]]
        return bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8))


class PhaseCodingAudioStego(StegoAlgorithmPlugin):
    name = "phase_coding"
    carrier_type = "audio"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        audio = carrier.samples.astype(np.float32)
        frame_size = 1024
        bits = "".join(f"{byte:08b}" for byte in payload)
        for index, bit in enumerate(bits):
            start = index * frame_size
            end = start + frame_size
            if end > audio.size:
                raise ValueError("Payload exceeds audio capacity")
            chunk = audio.flat[start:end]
            fft = np.fft.fft(chunk)
            phase = np.angle(fft)
            phase[1] += np.pi * int(bit)
            inverse = np.fft.ifft(np.abs(fft) * np.exp(1j * phase)).real
            audio.flat[start:end] = inverse
        carrier.samples = audio.astype(carrier.samples.dtype)
        return carrier

    def extract(self, carrier: Any, length: int, **kwargs: Any) -> bytes:
        audio = carrier.samples.astype(np.float32)
        frame_size = 1024
        bits = []
        for index in range(length * 8):
            start = index * frame_size
            end = start + frame_size
            chunk = audio.flat[start:end]
            fft = np.fft.fft(chunk)
            phase = np.angle(fft)
            bits.append("1" if phase[1] > 0 else "0")
        return bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8))
