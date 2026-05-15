from __future__ import annotations

import os
from typing import Tuple

from argon2.low_level import Type, hash_secret_raw
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def derive_key_argon2(password: bytes, salt: bytes | None = None, length: int = 32) -> Tuple[bytes, bytes]:
    salt = salt or os.urandom(16)
    key = hash_secret_raw(
        secret=password,
        salt=salt,
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=length,
        type=Type.ID,
    )
    return key, salt


def derive_key_pbkdf2(password: bytes, salt: bytes, length: int = 32, iterations: int = 200_000) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=length,
        salt=salt,
        iterations=iterations,
    )
    return kdf.derive(password)


def derive_key_hkdf(shared_secret: bytes, info: bytes = b"stegano_platform", length: int = 32) -> bytes:
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=length,
        salt=None,
        info=info,
    )
    return hkdf.derive(shared_secret)
