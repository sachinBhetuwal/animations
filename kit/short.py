"""ShortScene: the base of every scene file.

    import kit.short as ks
    class S02Slices(ks.Short3D):          # or ks.Short2D
        def construct(self):
            self.beat("B02.1", m.FadeIn(planes))

- configures 9:16 from the render profile (env VID_PROFILE: draft | final; default
  final) before the scene is made: call `kit.short.configure(__file__)` at import time;
- seeds `random` and `numpy` (G13);
- loads the video's script, voice (+lexicon) and look from the scene file's video folder;
- `beat(id, *anims)` speaks the beat with its per-phrase voice, plays one animation per
  [bracket] (bracket count checked), shows word-synced captions, logs the beat's times;
- captions are one pinned holder updated each frame from the caption track.
"""

from __future__ import annotations

import json
import os
import random
import sys
import tomllib
from pathlib import Path

import numpy as np

from kit import captions as K
from kit import script as S

PROFILES = {
    "draft": ((540, 960), 30),
    "final": ((720, 1280), 30),  # the plan from 2026-11-23: vid deliver upscales to 1080×1920 (older videos pin 1080/60 in project.toml)
}


def video_dir(scene_file: str | Path) -> Path:
    p = Path(scene_file).resolve().parent
    while not (p / "project.toml").exists():
        if p.parent == p:
            raise FileNotFoundError(f"no project.toml above {scene_file}")
        p = p.parent
    return p


def configure(scene_file: str | Path, profile: str | None = None):
    """Set m.config for the profile and make the video's look.py importable. Returns the Look."""
    import manimgx as m

    vd = video_dir(scene_file)
    if str(vd) not in sys.path:
        sys.path.insert(0, str(vd))
    profile = profile or os.environ.get("VID_PROFILE", "final")
    from kit.caption_layer import settings

    if settings(vd):
        os.environ["VID_CAPTION_LAYER"] = "1"
    else:
        os.environ.pop("VID_CAPTION_LAYER", None)
    (w, h), fps = PROFILES[profile]
    try:  # a video may override its profile's fps in project.toml [profiles.<profile>] (e.g. final at 30)
        import tomllib

        _pc = tomllib.loads((vd / "project.toml").read_text(encoding="utf-8-sig")).get("profiles", {})
        fps = int(_pc.get(profile, {}).get("fps", fps))
        _fmt = tomllib.loads((vd / "project.toml").read_text(encoding="utf-8-sig")).get("video", {}).get("format", "9:16")
        if "size" in _pc.get(profile, {}) and (profile == "final" or _fmt != "9:16"):  # 9:16 drafts keep 540×960
            w, h = (int(v) for v in _pc[profile]["size"])  # e.g. 720×1280 final, or a 16:9 video's 1280×720
        _cap = tomllib.loads((vd / "project.toml").read_text(encoding="utf-8-sig")).get("captions", {})
        if _cap.get("style") == "none":  # long form: no burned-in captions (the .srt goes to YouTube)
            os.environ["VID_NOCAPTIONS"] = "1"
    except (OSError, ValueError):
        pass
    m.config.pixel_width, m.config.pixel_height = w, h
    m.config.frame_rate = fps
    try:  # [mix] procedural_sfx = false: scenes render voice only; kit.mix adds sampled SFX cues
        import tomllib

        mixcfg = tomllib.loads((vd / "project.toml").read_text(encoding="utf-8")).get("mix", {})
        if mixcfg.get("procedural_sfx", True) is False:
            os.environ["VID_PROCEDURAL_SFX"] = "0"
    except (OSError, ValueError):
        pass
    from look import LOOK  # the video's

    m.config.background_color = LOOK.background
    return LOOK


class _ShortMixin:
    hold: float = 0.25  # default silence after a beat
    caption_gap: float = 0.6  # captions hide after this much silence

    def setup(self) -> None:
        import manimgx as m

        random.seed(0)
        np.random.seed(0)
        file = sys.modules[type(self).__module__].__file__
        self.vdir = video_dir(file)
        from look import LOOK
        from kit.cli import base_voice

        self.look = LOOK
        self.script = S.parse(self.vdir / "script" / "script.md")
        self.base_voice = base_voice(self.vdir.name)
        self.beat_log: list[dict] = []
        self._track: list[tuple[float, float, int, int | None]] = []  # start, end, chunk mob idx, active
        self._chunk_mobs: dict[tuple[int, int | None], object] = {}
        self._chunks: list[list[str]] = []
        self._caption = m.VGroup()
        self._caption_state = None
        self._caption.add_updater(self._update_caption)
        self.pin(self._caption)
        super().setup()

    # pinning: 3D scenes pin to the frame; 2D scenes just add
    def pin(self, *mobs) -> None:
        if hasattr(self, "add_fixed_in_frame_mobjects") and getattr(self, "three_d", False):
            self.add_fixed_in_frame_mobjects(*mobs)
        else:
            self.add(*mobs)

    # ── captions ────────────────────────────────────────────────────────────────────
    def _register_captions(self, speech, t0: float) -> None:
        words = speech.words
        for chunk in K.chunks(words, self.look.captions):
            ci = len(self._chunks)
            self._chunks.append([w.text for w in chunk])
            hl = bool(self.look.captions.active)  # no highlight: one state per chunk, not per word
            for k, w in enumerate(chunk):
                nxt = chunk[k + 1].start if k + 1 < len(chunk) else w.end
                self._track.append((t0 + w.start, t0 + max(nxt, w.end), ci, k if hl else 0))
            # hold the finished chunk (nothing highlighted) until the next starts or the gap ends
            self._track.append((t0 + chunk[-1].end, t0 + chunk[-1].end + self.caption_gap, ci, None))
        self._track.sort(key=lambda e: e[0])

    def _caption_at(self, t: float):
        # clean plates: the cover image, or captions added later (kit.caption_layer)
        if os.environ.get("VID_NOCAPTIONS") or os.environ.get("VID_CAPTION_LAYER"):
            return None
        best = None
        for s, e, ci, k in self._track:
            if s <= t + 1e-6 and t < e:
                best = (ci, k)  # later starts win
        return best

    def _update_caption(self, holder) -> None:
        state = self._caption_at(self.time)
        if state == self._caption_state:
            return
        self._caption_state = state
        holder.remove(*holder.submobjects)
        if state is None:
            return
        mob = self._chunk_mobs.get(state)
        if mob is None:
            mob = self._chunk_mobs[state] = K.chunk_mobject(self._chunks[state[0]], state[1], self.look.captions)
        holder.add(mob)

    def speech(self, text, voice=None):
        """One voice cache per video (scenes/voice), whichever folder the scene file is in."""
        from manimgx.audio import cached

        return cached(voice or self.base_voice, text, self.vdir / "scenes" / "voice")

    # ── beats ───────────────────────────────────────────────────────────────────────
    def beat(self, beat_id: str, *anims, hold: float | None = None):
        b = self.script.beats[beat_id]
        if anims and b.spans != len(anims):
            raise ValueError(f"{beat_id}: {b.spans} [spans] in the script, {len(anims)} animations given")
        voice = b.voice(self.base_voice)
        speech = self.speech(b.text, voice)
        t0 = self.time
        self._register_captions(speech, t0)
        script = b.script if anims else b.text
        self.say(script, *anims, voice=voice)
        t1 = self.time
        self.beat_log.append({"beat": beat_id, "start": round(t0, 3), "end": round(t1, 3),
                              "words": [[w.text, round(t0 + w.start, 3), round(t0 + w.end, 3)] for w in speech.words]})
        h = hold if hold is not None else self.hold if b.hold is None else b.hold
        if h > 0:
            self.wait(h)
        return speech

    # ── continuity (kit.state): a scene ends by saving what the next one starts from ──
    state: dict = {}

    def save_state(self, **values) -> None:
        """Remember the end state (camera trackers + named values) for the next scene file."""
        cam = self.camera
        if getattr(self, "three_d", False):
            values.update(phi=cam.phi_tracker.get_value(), theta=cam.theta_tracker.get_value(),
                          zoom=cam.zoom_tracker.get_value(), focal_distance=cam.focal_distance_tracker.get_value())
        self._end_state = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in values.items()}

    def load_state(self, prev: str) -> dict:
        """The end state another scene class saved (it must have been rendered first)."""
        p = self.vdir / "build" / "state" / f"{prev}.json"
        if not p.exists():
            raise FileNotFoundError(f"render {prev} first: {p} is missing")
        return json.loads(p.read_text(encoding="utf-8"))

    def tear_down(self) -> None:
        out = self.vdir / "build" / "beats"
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{type(self).__name__}.json").write_text(json.dumps(self.beat_log, indent=1), encoding="utf-8")
        if getattr(self, "_end_state", None) is not None:
            st = self.vdir / "build" / "state"
            st.mkdir(parents=True, exist_ok=True)
            (st / f"{type(self).__name__}.json").write_text(json.dumps(self._end_state, indent=1), encoding="utf-8")
        super().tear_down()


def _classes():
    import manimgx as m

    class Short2D(_ShortMixin, m.Scene):
        pass

    class Short3D(_ShortMixin, m.ThreeDScene):
        pass

    return Short2D, Short3D


Short2D, Short3D = _classes()
