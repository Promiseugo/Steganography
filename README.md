# Stegano Platform

Enterprise-grade Python steganography and multimedia security platform.

## Features

- Modular carrier support for images, audio, video, streaming, and text-based steganography
- AI-assisted embedding and concealment optimization
- Motion-aware video embedding and anti-forensic protections
- Real-time VoIP/RTP stream processing
- Distributed payload fragmentation with threshold reconstruction
- Strong cryptographic pipeline with AES-GCM, ChaCha20-Poly1305, RSA/ECC hybrid encryption
- Built-in steganalysis, forensic reporting, and quality metrics
- CLI interface using Typer and Rich

## Install

```bash
python -m pip install -e .
```

## Quickstart

Embed a payload in an image:

```bash
stegano_platform embed --carrier sample.png --payload secret.zip --output output.png --algorithm adaptive_lsb --password "CorrectHorseBatteryStaple"
```

Analyze a carrier for suspicious artifacts:

```bash
stegano_platform analyze --input output.png --report report.json
```

Distribute a payload across multiple carriers:

```bash
stegano_platform distribute --carriers cover1.png cover2.wav cover3.mp4 --payload secret.bin --output fragments/
```

Stream steganography over VoIP:

```bash
stegano_platform stream --voip --mode stealth
```

## Documentation

See `docs/architecture.md` and `docs/threat_model.md` for platform design and security considerations.
