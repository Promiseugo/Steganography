from __future__ import annotations

import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import numpy as np
import soundfile as sf


@dataclass
class AudioCarrier:
    path: Path
    samples: np.ndarray
    samplerate: int
    channels: int

    @classmethod
    def load(cls, path: Path) -> "AudioCarrier":
        data, samplerate = sf.read(path, dtype="int16")
        channels = 1 if data.ndim == 1 else data.shape[1]
        return cls(path=path, samples=data, samplerate=samplerate, channels=channels)

    @classmethod
    def validate(cls, path: Path) -> bool:
        supported = {"WAV", "FLAC"}
        return path.suffix.replace(".", "").upper() in supported

    def save(self, output: Path) -> None:
        sf.write(output, self.samples, self.samplerate, subtype="PCM_16")

    def capacity_bits(self) -> int:
        return int(self.samples.size)
