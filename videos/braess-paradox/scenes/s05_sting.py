"""S05 (B05.1–3): close the shortcut: back to 65; the name; one road less (loops to frame 0)."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from common import film, ks  # sets the profile before manimgx is configured


class S05Sting(ks.Short3D):
    def construct(self) -> None:
        film(self, ('B05.1', 'B05.2', 'B05.3'), 0.9)
