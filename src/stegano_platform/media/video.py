from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np


@dataclass
class VideoCarrier:
    path: Path
    frames: list[np.ndarray]
    fps: float
    width: int
    height: int

    @classmethod
    def load(cls, path: Path) -> "VideoCarrier":
        capture = cv2.VideoCapture(str(path))
        frames: list[np.ndarray] = []
        fps = capture.get(cv2.CAP_PROP_FPS) or 24.0
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        while True:
            success, frame = capture.read()
            if not success:
                break
            frames.append(frame)
        capture.release()
        return cls(path=path, frames=frames, fps=fps, width=width, height=height)

    @classmethod
    def validate(cls, path: Path) -> bool:
        supported = {"MP4", "AVI", "MKV"}
        return path.suffix.replace(".", "").upper() in supported

    def save(self, output: Path) -> None:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(output), fourcc, self.fps, (self.width, self.height))
        for frame in self.frames:
            writer.write(frame)
        writer.release()

    def frame_count(self) -> int:
        return len(self.frames)
