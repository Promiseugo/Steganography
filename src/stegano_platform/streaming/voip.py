from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass
from typing import Any

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn


@dataclass
class RTPPacket:
    sequence: int
    timestamp: int
    payload: bytes
    marker: bool = False


class VoIPStreamEmbedder:
    def __init__(self, jitter_tolerance: float = 0.1) -> None:
        self.jitter_tolerance = jitter_tolerance
        self.console = Console()

    async def embed_payload(self, audio_chunk: bytes, payload_bits: str) -> RTPPacket:
        sequence = random.randint(0, 65535)
        timestamp = random.randint(0, 2 ** 32 - 1)
        packet_payload = audio_chunk[: -len(payload_bits)] + payload_bits.encode("utf-8")
        return RTPPacket(sequence=sequence, timestamp=timestamp, payload=packet_payload)

    async def stream(self, payload: bytes, rate: int = 5) -> None:
        bitstream = "".join(f"{byte:08b}" for byte in payload)
        progress = Progress(SpinnerColumn(), TextColumn("[bold green]Streaming RTP payload..."), TimeElapsedColumn())
        with progress:
            task = progress.add_task("stream", total=len(bitstream))
            while bitstream:
                chunk, bitstream = bitstream[:128], bitstream[128:]
                packet = await self.embed_payload(chunk.encode("utf-8"), chunk)
                progress.update(task, advance=len(chunk))
                await asyncio.sleep(1 / rate)
                self.console.log(f"packet-seq={packet.sequence} timestamp={packet.timestamp}")


class VoIPStreamProcessor:
    def __init__(self) -> None:
        self.buffer: list[RTPPacket] = []

    def receive_packet(self, packet: RTPPacket) -> None:
        self.buffer.append(packet)
        self.buffer.sort(key=lambda pkt: pkt.sequence)

    def recover_payload(self) -> bytes:
        data = b"".join(pkt.payload for pkt in self.buffer)
        return data
