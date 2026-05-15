# Threat Model

## Goals

- Protect hidden communication confidentiality and integrity.
- Reduce statistical detectability by adaptive embedding and randomized placement.
- Provide anti-forensic capabilities for research and defensive experimentation.
- Enable distributed secret payload recovery with threshold-based reconstruction.

## Adversaries

- Steganalysis tools using histogram analysis, chi-square analysis, and RS analysis.
- Machine learning detectors trained on carrier statistics.
- Network monitors inspecting RTP/VoIP packet timing and payload anomalies.
- Forensic analysts comparing original and suspect carriers.

## Mitigations

- All payloads are encrypted using authenticated ciphers.
- Embedding positions are randomized and seeded by cryptographic material.
- Motion-aware and noise-aware algorithms prefer high-entropy regions.
- Metadata stripping and carrier validation reduce forensic footprint.
- Distributed fragmenting isolates payload pieces across diverse carriers.
