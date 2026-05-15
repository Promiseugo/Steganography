from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal, Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.asymmetric.ec import ECDH
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


CipherAlgorithm = Literal["AES-GCM", "ChaCha20-Poly1305"]


@dataclass(frozen=True)
class EncryptionResult:
    ciphertext: bytes
    nonce: bytes
    tag: bytes | None
    salt: bytes | None = None


def encrypt_payload(payload: bytes, key: bytes, algorithm: CipherAlgorithm = "AES-GCM") -> EncryptionResult:
    if algorithm == "AES-GCM":
        nonce = os.urandom(12)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, payload, None)
        return EncryptionResult(ciphertext=ciphertext, nonce=nonce, tag=None)

    if algorithm == "ChaCha20-Poly1305":
        nonce = os.urandom(12)
        chacha = ChaCha20Poly1305(key)
        ciphertext = chacha.encrypt(nonce, payload, None)
        return EncryptionResult(ciphertext=ciphertext, nonce=nonce, tag=None)

    raise ValueError(f"Unsupported algorithm: {algorithm}")


def decrypt_payload(result: EncryptionResult, key: bytes, algorithm: CipherAlgorithm = "AES-GCM") -> bytes:
    if algorithm == "AES-GCM":
        aesgcm = AESGCM(key)
        return aesgcm.decrypt(result.nonce, result.ciphertext, None)

    if algorithm == "ChaCha20-Poly1305":
        chacha = ChaCha20Poly1305(key)
        return chacha.decrypt(result.nonce, result.ciphertext, None)

    raise ValueError(f"Unsupported algorithm: {algorithm}")


def hybrid_encrypt(payload: bytes, recipient_public_key, ephemeral_private_key=None) -> tuple[bytes, bytes]:
    if ephemeral_private_key is None:
        recipient_public_key = recipient_public_key
    if isinstance(recipient_public_key, rsa.RSAPublicKey):
        encrypted_key = recipient_public_key.encrypt(
            os.urandom(32),
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
        )
        return encrypted_key, payload
    raise ValueError("Unsupported hybrid encryption public key type")
