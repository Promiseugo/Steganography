from __future__ import annotations

import cv2
import numpy as np
from typing import Any

from .base import StegoAlgorithmPlugin


class FrameLevelVideoStego(StegoAlgorithmPlugin):
    name = "frame_level"
    carrier_type = "video"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        bits = "".join(f"{byte:08b}" for byte in payload)
        frame_idx = 0
        bit_idx = 0
        for frame in carrier.frames:
            if bit_idx >= len(bits):
                break
            h, w, _ = frame.shape
            for y in range(h):
                for x in range(w):
                    if bit_idx >= len(bits):
                        break
                    frame[y, x, 0] = (frame[y, x, 0] & ~1) | int(bits[bit_idx])
                    bit_idx += 1
                if bit_idx >= len(bits):
                    break
            carrier.frames[frame_idx] = frame
            frame_idx += 1
        if bit_idx < len(bits):
            raise ValueError("Payload exceeds video capacity")
        return carrier

    def extract(self, carrier: Any, length: int, **kwargs: Any) -> bytes:
        bits = []
        needed = length * 8
        for frame in carrier.frames:
            if len(bits) >= needed:
                break
            h, w, _ = frame.shape
            for y in range(h):
                for x in range(w):
                    if len(bits) >= needed:
                        break
                    bits.append(str(int(frame[y, x, 0] & 1)))
                if len(bits) >= needed:
                    break
        return bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8))


class MotionAdaptiveVideoStego(StegoAlgorithmPlugin):
    name = "motion_adaptive"
    carrier_type = "video"

    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        flows = []
        prev_gray = cv2.cvtColor(carrier.frames[0], cv2.COLOR_BGR2GRAY)
        for frame in carrier.frames[1:]:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            flows.append(np.linalg.norm(flow, axis=2))
            prev_gray = gray
        motion = np.concatenate([f.flatten() for f in flows])
        preferred = np.argsort(motion)[::-1]
        bits = "".join(f"{byte:08b}" for byte in payload)
        capacity = sum(frame.size for frame in carrier.frames)
        if len(bits) > capacity:
            raise ValueError("Payload exceeds video capacity")
        bit_idx = 0
        for idx in preferred:
            if bit_idx >= len(bits):
                break
            frame_index = idx // (carrier.width * carrier.height)
            pixel_index = idx % (carrier.width * carrier.height)
            y = pixel_index // carrier.width
            x = pixel_index % carrier.width
            frame = carrier.frames[frame_index]
            frame[y, x, 0] = (frame[y, x, 0] & ~1) | int(bits[bit_idx])
            carrier.frames[frame_index] = frame
            bit_idx += 1
        return carrier

    def extract(self, carrier: Any, length: int, **kwargs: Any) -> bytes:
        bits = []
        needed = length * 8
        for frame in carrier.frames:
            if len(bits) >= needed:
                break
            h, w, _ = frame.shape
            for y in range(h):
                for x in range(w):
                    if len(bits) >= needed:
                        break
                    bits.append(str(int(frame[y, x, 0] & 1)))
                if len(bits) >= needed:
                    break
        return bytes(int("".join(bits[i : i + 8]), 2) for i in range(0, len(bits), 8))
