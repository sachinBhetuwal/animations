"""Hardest assets first (short-lookdev rule): render the 3 hardest assets at their closest camera
distance against the real environment in 2 variants each, before building the rest of the stills.

Usage (one at a time under the 9 GB memory cap):
    systemd-run --user --scope -q -p MemoryMax=9G -p MemorySwapMax=4G -- \
      PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phone-charging/board/test_assets.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m

import bench as B
import stage
from kit import stills

m.config.pixel_width, m.config.pixel_height = 1080, 1920
OUT = HERE / "assets_test"
OUT.mkdir(parents=True, exist_ok=True)


def add_env(scene, eye, target, fov, at=(500, 900), place="desk", warn_red=0.0):
    v = stage.shot(eye, target, fov, at)
    stage.aim(scene, v)
    az = (v["theta"] + 180.0) % 360.0
    scene.add(B.studio_backdrop(round(az), 95.0), B.workbench())
    stage.lights(scene, place, warn_red=warn_red)
    return v


def occ_80():
    """4 out of 5 spots taken on every floor (columns 0, 1, 2, 3 full; column 4 open)."""
    return {(fi, bi): "#FFC83B" for fi in range(6) for bi in range(4)}


TESTS = {}


def test(name):
    def deco(fn):
        TESTS[name] = fn
        return fn
    return deco


# ── Asset 1: Docked smartphone + 10 glowing 3D battery blocks + twin OLED timer modules ──
@test("asset1_desk_v1")
def _(self):
    # Variant 1: Silver anodized phone chassis, 20W fast charger in front-left foreground, twin OLED timers
    add_env(self, (-0.05, -8.5, 6.2), (-0.05, -0.15, 0.72), 48, at=(505, 860), place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=100, fast_tail_red=True, header_sub="80-100% SLOW", variant=1),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=False, pitch_deg=28.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "0% -> 80% FAST", accent="#FFC83B", bar_frac=0.92, variant=1),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "34 MIN", "80% -> 100% SLOW", accent="#FF4B42", bar_frac=0.88, variant=1),
    )


@test("asset1_desk_v2")
def _(self):
    # Variant 2: Dark slate phone chassis, 100W laptop brick in front-left foreground, twin OLED timers
    add_env(self, (-0.05, -8.5, 6.2), (-0.05, -0.15, 0.72), 48, at=(505, 860), place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=80, fast_tail_red=True, header_sub="80% · TAPERING", variant=2),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=True, bottleneck_red=True, pitch_deg=24.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "0% -> 80% FAST", accent="#FFC83B", bar_frac=0.92, variant=2),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "34 MIN", "80% -> 100% SLOW", accent="#FF4B42", bar_frac=0.88, variant=2),
    )


# ── Asset 2: 6-story Carbon Shelf Garage + Seated Golden Ions at Closest Distance ─────────
@test("asset2_garage_v1")
def _(self):
    # Variant 1: Close-up on shelves L2..L4, new ion squeezing through the clear vertical channel above bays 1 & 2
    add_env(self, (-1.55, -3.95, 2.35), (0.68, 0.0, 1.98), 46, at=(480, 820), place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            telemetry_title="CARBON ANODE",
            telemetry_val="80% · 4/5 FULL",
            telemetry_sub="SQUEEZING TO BACK",
            telemetry_acc="#FFD23F",
            throttle_frac=0.55,
            throttle_col="#FFD23F",
            variant=1,
        ),
        # Squeezing ions routed in the mid-channel gap (z = fz + 0.34, midpoint between seated ion top and upper shelf bottom)
        B.free_ions([
            ((0.16, -0.08, B.FLOOR_ZS[2] + 0.33), "#FFC83B"),
            ((0.60, -0.08, B.FLOOR_ZS[3] + 0.33), "#FFC83B"),
        ], radius=0.098),
    )


@test("asset2_garage_v2")
def _(self):
    # Variant 2: High-contrast blue-slate honeycomb lattice, squeezing ion dropping into the open column-5 bay at the back
    add_env(self, (-1.55, -3.95, 2.35), (0.68, 0.0, 1.98), 46, at=(480, 820), place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            telemetry_title="CARBON ANODE",
            telemetry_val="80% · 4/5 FULL",
            telemetry_sub="REACHING BAY 5",
            telemetry_acc="#36D6E7",
            throttle_frac=0.35,
            throttle_col="#36D6E7",
            variant=2,
        ),
        B.free_ions([
            ((1.70,  0.00, B.FLOOR_ZS[2] + 0.25), "#FFC83B"),
            ((1.04, -0.08, B.FLOOR_ZS[3] + 0.33), "#FFC83B"),
        ], radius=0.098),
    )


# ── Asset 3: Metallic Silver Lithium Dendrite Spikes at Closest Distance ─────────────────
@test("asset3_spikes_v1")
def _(self):
    # Variant 1: Smooth contiguous branching metallic silver dendrite needles reaching the separator at x = -0.80
    add_env(self, (-1.55, -3.45, 2.25), (-0.05, 0.0, 1.98), 44, at=(500, 820), place="cell", warn_red=1.0)
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            telemetry_title="OVER-CURRENT",
            telemetry_val="METAL SPIKES",
            telemetry_sub="LITHIUM PLATING",
            telemetry_acc="#FF4B42",
            throttle_frac=1.0,
            throttle_col="#FF4B42",
            variant=1,
        ),
        B.dendrite_spikes(floors=(1, 2, 3, 4), growth=1.0, variant=1),
    )


@test("asset3_spikes_v2")
def _(self):
    # Variant 2: Denser 6-branch crystalline silver dendrites + incoming golden ions blocked cleanly in the channel
    add_env(self, (-1.55, -3.45, 2.25), (-0.05, 0.0, 1.98), 44, at=(500, 820), place="cell", warn_red=1.0)
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            telemetry_title="OVER-CURRENT",
            telemetry_val="METAL SPIKES",
            telemetry_sub="LITHIUM PLATING",
            telemetry_acc="#FF4B42",
            throttle_frac=1.0,
            throttle_col="#FF4B42",
            variant=2,
        ),
        B.dendrite_spikes(floors=(1, 2, 3, 4), growth=1.0, variant=2),
        # Blocked golden ions positioned in the open electrolyte channel (x = -0.56, y = -0.34) clear of spikes & separator
        B.free_ions([
            ((-0.56, -0.34, B.FLOOR_ZS[2] + 0.25), "#FFC83B"),
            ((-0.54, -0.34, B.FLOOR_ZS[3] + 0.25), "#FFC83B"),
        ], radius=0.108),
    )


def render_one(name: str):
    build_fn = TESTS[name]

    class AssetStill(m.ThreeDScene):
        def construct(self):
            build_fn(self)
            self.wait(0.1)

    stills.grab(AssetStill, ["end"])["end"].convert("RGB").save(OUT / f"{name}.png")
    print(f"Rendered {OUT / f'{name}.png'}", flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or list(TESTS):
        render_one(name)
