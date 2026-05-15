from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, List

import numpy as np


@dataclass
class Fragment:
    id: int
    index: int
    threshold: int
    total: int
    data: bytes


def _finite_field_add(a: int, b: int, prime: int) -> int:
    return (a + b) % prime


def _finite_field_mul(a: int, b: int, prime: int) -> int:
    return (a * b) % prime


def _lagrange_interpolate(x: int, x_s: list[int], y_s: list[int], prime: int) -> int:
    result = 0
    for i in range(len(x_s)):
        numerator, denominator = 1, 1
        for j in range(len(x_s)):
            if i == j:
                continue
            numerator = _finite_field_mul(numerator, x - x_s[j], prime)
            denominator = _finite_field_mul(denominator, x_s[i] - x_s[j], prime)
        result = _finite_field_add(result, _finite_field_mul(y_s[i], pow(denominator, -1, prime), prime), prime)
    return result


def split_payload(payload: bytes, threshold: int, shards: int) -> list[Fragment]:
    if threshold < 2 or threshold > shards:
        raise ValueError("Threshold must be between 2 and number of shards")
    prime = 2 ** 61 - 1
    secret_int = int.from_bytes(payload, "big")
    coefficients = [secret_int] + [int.from_bytes(os.urandom(len(payload)), "big") % prime for _ in range(threshold - 1)]
    fragments: list[Fragment] = []
    for idx in range(1, shards + 1):
        x = idx
        y = 0
        for power, coef in enumerate(coefficients):
            y = _finite_field_add(y, _finite_field_mul(coef, pow(x, power, prime), prime), prime)
        fragments.append(Fragment(id=idx, index=idx, threshold=threshold, total=shards, data=y.to_bytes(len(payload) + 8, "big")))
    return fragments


def recover_payload(fragments: list[Fragment]) -> bytes:
    threshold = fragments[0].threshold
    prime = 2 ** 61 - 1
    x_s = [frag.index for frag in fragments[:threshold]]
    y_s = [int.from_bytes(frag.data, "big") for frag in fragments[:threshold]]
    secret = _lagrange_interpolate(0, x_s, y_s, prime)
    return secret.to_bytes((secret.bit_length() + 7) // 8, "big")
