from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn

from stegano_platform.analysis.forensic import analyze_image, ForensicReport
from stegano_platform.crypto.kdf import derive_key_argon2
from stegano_platform.crypto.encryption import encrypt_payload, decrypt_payload
from stegano_platform.core.config import AppConfig
from stegano_platform.core.logging import configure_logging, get_logger
from stegano_platform.media.image import ImageCarrier
from stegano_platform.plugins.registry import PluginRegistry
from stegano_platform.algorithms.image_algorithms import AdaptiveLSBStego, DCTImageStego, LSBImageStego

app = typer.Typer()
console = Console()
logger = get_logger("stegano_platform")
plugin_registry = PluginRegistry()
plugin_registry.register(LSBImageStego)
plugin_registry.register(AdaptiveLSBStego)
plugin_registry.register(DCTImageStego)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    config = AppConfig()
    configure_logging(level=config.log_level)
    if ctx.invoked_subcommand is None:
        console.print("[bold green]Stegano Platform CLI ready. Use --help for commands.")


@app.command()
def embed(
    carrier: Path = typer.Option(..., exists=True, help="Carrier path."),
    payload: Path = typer.Option(..., exists=True, help="Payload file path."),
    output: Path = typer.Option(..., help="Output carrier path."),
    algorithm: str = typer.Option("adaptive_lsb", help="Embedding algorithm."),
    password: str = typer.Option(..., prompt=True, hide_input=True),
) -> None:
    """Embed a payload into a carrier with encryption and adaptive concealment."""
    plugin_cls = plugin_registry.get(algorithm)
    if plugin_cls is None:
        raise typer.BadParameter(f"Unsupported algorithm: {algorithm}")
    with payload.open("rb") as handle:
        plain = handle.read()
    key, salt = derive_key_argon2(password.encode("utf-8"))
    encrypted = encrypt_payload(plain, key)
    image = ImageCarrier.load(carrier)
    stego = plugin_cls()
    carrier_out = stego.embed(image, encrypted.ciphertext, seed=int.from_bytes(salt, "big") % (2 ** 32))
    carrier_out.save(output)
    console.print(f"[bold green]Payload embedded into {output}")


@app.command()
def analyze(
    input: Path = typer.Option(..., exists=True, help="Carrier to analyze."),
    reference: Optional[Path] = typer.Option(None, exists=True, help="Optional reference carrier."),
    report: Optional[Path] = typer.Option(None, help="JSON forensic report output."),
) -> None:
    """Analyze a carrier for steganographic artifacts and quality metrics."""
    result = analyze_image(input, reference)
    if report:
        result.to_json(report)
        console.print(f"[bold green]Report generated at {report}")
    else:
        console.print(result.summary)


@app.command()
def distribute(
    carriers: list[Path] = typer.Argument(..., exists=True),
    payload: Path = typer.Option(..., exists=True),
    output_dir: Path = typer.Option(..., help="Directory for fragment outputs."),
    threshold: int = typer.Option(2, help="Reconstruction threshold."),
) -> None:
    """Split a payload into distributed fragments for multi-carrier concealment."""
    from stegano_platform.distributed.orchestrator import DistributedOrchestrator

    orchestrator = DistributedOrchestrator()
    with payload.open("rb") as handle:
        data = handle.read()
    plan = orchestrator.create_fragments(data, threshold, carriers)
    output_dir.mkdir(parents=True, exist_ok=True)
    for carrier, fragment in orchestrator.assign_fragments(plan).items():
        path = output_dir / f"fragment_{carrier.stem}_{fragment.index}.bin"
        path.write_bytes(fragment.data)
    console.print(f"[bold green]Fragments written to {output_dir}")


@app.command()
def stream(
    voip: bool = typer.Option(False, help="Use VoIP RTP stream mode."),
    payload: Optional[Path] = typer.Option(None, exists=True, help="Payload to stream."),
    mode: str = typer.Option("stealth", help="Operational mode."),
) -> None:
    """Stream steganographic payloads in real-time."""
    if voip:
        from stegano_platform.streaming.voip import VoIPStreamEmbedder

        embedder = VoIPStreamEmbedder()
        if payload is None:
            raise typer.BadParameter("Payload is required for VoIP streaming.")
        data = payload.read_bytes()
        console.print(f"[bold green]Starting VoIP streaming in {mode} mode")
        import asyncio

        asyncio.run(embedder.stream(data))
    else:
        console.print("[yellow]Only VoIP streaming is supported in this release.")


def run() -> None:
    app()


if __name__ == "__main__":
    run()
