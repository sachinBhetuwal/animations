"""kit: shared building blocks for the 9:16 explainer pipeline.

Modules are imported on demand so a script that only needs narration does not pay for the
renderer: `from kit import narrate`, `from kit import script`.
"""

__version__ = "0.1.0"

import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
"""The workspace root (animations\\)."""


def ffmpeg() -> str:
    """The ffmpeg binary bundled with the imageio-ffmpeg wheel."""
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()
