from stegano_platform.crypto.kdf import derive_key_argon2, derive_key_pbkdf2, derive_key_hkdf
from stegano_platform.crypto.encryption import encrypt_payload, decrypt_payload


def test_derive_key_argon2_consistent() -> None:
    password = b"test-password"
    key, salt = derive_key_argon2(password)
    assert len(key) == 32
    assert len(salt) == 16


def test_derive_key_pbkdf2() -> None:
    password = b"test-password"
    salt = b"0123456789abcdef"
    key = derive_key_pbkdf2(password, salt)
    assert len(key) == 32


def test_encrypt_decrypt_roundtrip() -> None:
    key, _ = derive_key_argon2(b"other-password")
    payload = b"secret data"
    result = encrypt_payload(payload, key, algorithm="AES-GCM")
    recovered = decrypt_payload(result, key, algorithm="AES-GCM")
    assert recovered == payload
