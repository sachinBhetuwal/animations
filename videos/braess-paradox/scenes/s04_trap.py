"""S04 (B04.1–6): every driver crosses both bridges: 80 minutes."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from common import film, ks  # sets the profile before manimgx is configured


class S04Trap(ks.Short3D):
    def construct(self) -> None:
        film(self, ('B04.1', 'B04.2', 'B04.3', 'B04.4', 'B04.5', 'B04.6'))
