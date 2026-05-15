from stegano_platform.media.text import TextCarrier


def test_zero_width_encode_decode() -> None:
    original = "hello"
    encoded = TextCarrier.encode_zero_width(original)
    decoded = TextCarrier.decode_zero_width(encoded)
    assert decoded == original


def test_whitespace_encode_decode() -> None:
    original = "data"
    encoded = TextCarrier.encode_whitespace(original)
    decoded = TextCarrier.decode_whitespace(encoded)
    assert decoded == original
