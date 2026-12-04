"""S02 (B02.1–4): two ways to work: a narrow bridge and a long road each; 65 minutes."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from common import film, ks  # sets the profile before manimgx is configured


class S02Network(ks.Short3D):
    def construct(self) -> None:
        film(self, ('B02.1', 'B02.2', 'B02.3', 'B02.4'))
