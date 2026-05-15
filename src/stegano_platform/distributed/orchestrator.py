from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from stegano_platform.distributed.fragments import Fragment, recover_payload, split_payload
from stegano_platform.media.image import ImageCarrier
from stegano_platform.media.audio import AudioCarrier
from stegano_platform.media.video import VideoCarrier


@dataclass
class DistributedPlan:
    fragments: list[Fragment]
    carriers: list[Path]


class DistributedOrchestrator:
    def create_fragments(self, payload: bytes, threshold: int, carriers: Iterable[Path]) -> DistributedPlan:
        carriers_list = list(carriers)
        fragments = split_payload(payload, threshold, len(carriers_list))
        return DistributedPlan(fragments=fragments, carriers=carriers_list)

    def assign_fragments(self, plan: DistributedPlan) -> dict[Path, Fragment]:
        assignment = {carrier: fragment for carrier, fragment in zip(plan.carriers, plan.fragments)}
        return assignment

    def recover(self, fragment_files: Iterable[Path]) -> bytes:
        fragments: list[Fragment] = []
        for path in fragment_files:
            with path.open("rb") as handle:
                data = handle.read()
            fragments.append(Fragment(id=0, index=0, threshold=0, total=0, data=data))
        return recover_payload(fragments)
