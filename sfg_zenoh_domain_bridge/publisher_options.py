from __future__ import annotations

from dataclasses import dataclass

import zenoh
import zenoh.ext


@dataclass(frozen=True)
class PublisherOptions:
    congestion_control: zenoh.CongestionControl
    reliability: zenoh.Reliability
    cache: zenoh.ext.CacheConfig | None
    sample_miss_detection: zenoh.ext.MissDetectionConfig | None
    detection: bool
