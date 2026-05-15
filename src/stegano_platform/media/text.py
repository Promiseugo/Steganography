from __future__ import annotations

from dataclasses import dataclass

ZERO_WIDTH_CHARS = {
    "zero_width_space": "\u200b",
    "zero_width_non_joiner": "\u200c",
    "zero_width_joiner": "\u200d",
    "zero_width_no_break_space": "\ufeff",
}

WHITESPACE_CHARS = {
    "space": " ",
    "tab": "\t",
    "line_feed": "\n",
}


@dataclass
class TextCarrier:
    payload: str

    @classmethod
    def encode_zero_width(cls, message: str) -> str:
        bits = "".join(f"{ord(ch):08b}" for ch in message)
        encoded = "".join(ZERO_WIDTH_CHARS["zero_width_space"] if bit == "0" else ZERO_WIDTH_CHARS["zero_width_non_joiner"] for bit in bits)
        return encoded

    @classmethod
    def decode_zero_width(cls, carrier: str) -> str:
        bits = "".join("0" if ch == ZERO_WIDTH_CHARS["zero_width_space"] else "1" for ch in carrier if ch in ZERO_WIDTH_CHARS.values())
        return "".join(chr(int(bits[i : i + 8], 2)) for i in range(0, len(bits), 8))

    @classmethod
    def encode_whitespace(cls, message: str) -> str:
        bits = "".join(f"{ord(ch):08b}" for ch in message)
        return "".join(WHITESPACE_CHARS["space"] if bit == "0" else WHITESPACE_CHARS["tab"] for bit in bits)

    @classmethod
    def decode_whitespace(cls, carrier: str) -> str:
        bits = "".join("0" if ch == WHITESPACE_CHARS["space"] else "1" for ch in carrier if ch in WHITESPACE_CHARS.values())
        return "".join(chr(int(bits[i : i + 8], 2)) for i in range(0, len(bits), 8))
