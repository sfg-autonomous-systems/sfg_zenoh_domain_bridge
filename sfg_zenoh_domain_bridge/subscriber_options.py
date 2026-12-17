from __future__ import annotations

from dataclasses import dataclass

import zenoh
import zenoh.ext


@dataclass(frozen=True)
class SubscriberOptions:
    allowed_origin: zenoh.Locality | None
    history: zenoh.ext.HistoryConfig | None
    recovery: zenoh.ext.RecoveryConfig | None
    detection: bool
