"""S01 (B01.1–3): a closed street, traffic better; then the city folds into a little town."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from common import film, ks  # sets the profile before manimgx is configured


class S01Hook(ks.Short3D):
    def construct(self) -> None:
        film(self, ('B01.1', 'B01.2', 'B01.3'))
