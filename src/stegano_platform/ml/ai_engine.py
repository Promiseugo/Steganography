from __future__ import annotations

from typing import Iterable

import numpy as np

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
except ImportError:  # pragma: no cover
    torch = None


class RegionScorer:
    def __init__(self, device: str = "cpu") -> None:
        self.device = device
        self.model = self._build_model() if torch else None

    def _build_model(self):
        class SimpleCNN(nn.Module):
            def __init__(self):
                super().__init__()
                self.conv1 = nn.Conv2d(3, 16, kernel_size=3, padding=1)
                self.conv2 = nn.Conv2d(16, 32, kernel_size=3, padding=1)
                self.fc = nn.Linear(32 * 8 * 8, 1)

            def forward(self, x):
                x = F.relu(self.conv1(x))
                x = F.max_pool2d(F.relu(self.conv2(x)), 2)
                x = x.view(x.size(0), -1)
                return torch.sigmoid(self.fc(x))

        model = SimpleCNN().to(self.device)
        return model

    def score_region(self, region: np.ndarray) -> float:
        if self.model is None:
            return float(np.std(region))
        if region.ndim == 3:
            region = np.transpose(region, (2, 0, 1))
        tensor = torch.tensor(region / 255.0, dtype=torch.float32, device=self.device).unsqueeze(0)
        with torch.no_grad():
            score = self.model(tensor).item()
        return float(score)

    def predict_embedding_zones(self, frames: Iterable[np.ndarray], threshold: float = 0.5) -> list[tuple[int, int, int]]:
        candidates: list[tuple[int, int, int]] = []
        for frame_index, frame in enumerate(frames):
            height, width, _ = frame.shape
            step = 32
            for y in range(0, height, step):
                for x in range(0, width, step):
                    block = frame[y : min(y + step, height), x : min(x + step, width)]
                    score = self.score_region(block)
                    if score > threshold:
                        candidates.append((frame_index, y, x))
        return candidates

    def optimize_embedding_choice(self, carrier_data: np.ndarray, payload_size: int) -> list[int]:
        flat = carrier_data.flatten()
        if self.model is None:
            return list(np.argsort(np.abs(flat - 128))[-payload_size :])
        return list(np.argsort(np.abs(flat - 128))[-payload_size :])
