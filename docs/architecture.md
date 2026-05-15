# Architecture Overview

The Stegano Platform is structured as a modular, layered security framework:

- `src/stegano_platform/core/` — application settings, logging, and event bus.
- `src/stegano_platform/crypto/` — authenticated encryption, key derivation, and key management.
- `src/stegano_platform/media/` — carrier abstractions for image, audio, video, and text.
- `src/stegano_platform/algorithms/` — interchangeable embedding/extraction plugins.
- `src/stegano_platform/ml/` — AI-assisted region scoring and concealment optimization.
- `src/stegano_platform/distributed/` — payload fragmentation and multi-carrier orchestration.
- `src/stegano_platform/streaming/` — real-time packet and VoIP embedding support.
- `src/stegano_platform/analysis/` — steganalysis, noise profiling, and quality metrics.
- `src/stegano_platform/plugins/` — plugin discovery and registry for extensibility.

## Design principles

- Separation of concerns through package boundaries.
- Plugin architecture for algorithm interchangeability.
- Data-driven carrier validation and capacity estimation.
- Secure encryption layer before embedding.
- Async-friendly streaming interfaces.
- Integration-ready for ML, GPU, cloud, and distributed systems.
