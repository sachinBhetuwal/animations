"""Gate C stills in the final renderer, 1080×1920 (rendered without captions so phone_sheet.py
draws the real glass-pop captions): one hero per section (hero_s01..hero_s05) and a before/after
pair (key_<beat>_a.png / key_<beat>_b.png) for every beat in the video.

From the workspace root:
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phone-charging/board/lookdev.py
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phone-charging/board/lookdev.py key_B01.1_a
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m

import bench as B
import stage
from kit import stills

m.config.pixel_width, m.config.pixel_height = 1080, 1920


def add_env(scene, eye, target, fov, at=(500, 860), place="desk", warn_red=0.0):
    v = stage.shot(eye, target, fov, at)
    stage.aim(scene, v)
    az = (v["theta"] + 180.0) % 360.0
    scene.add(B.studio_backdrop(round(az), 95.0), B.workbench())
    stage.lights(scene, place, warn_red=warn_red)
    return v


def occ_empty_10():
    """10% charge: only 3 deep back bays occupied out of 30; all front bays 1..4 wide open."""
    return {(0, 4): "#FFC83B", (2, 4): "#FFC83B", (4, 4): "#FFC83B"}


def occ_front_snap():
    """B03.1_b: fast stream of golden ions snapping straight into the open front-row bays (column 1)."""
    d = dict(occ_empty_10())
    for fi in range(6):
        d[(fi, 0)] = "#FFC83B"
        if fi % 2 == 0:
            d[(fi, 1)] = "#FFC83B"
    return d


def occ_mid_45():
    """B02.3_b: first waves of ions parked across bays 1..2 on all 6 floors."""
    return {(fi, bi): "#FFC83B" for fi in range(6) for bi in (0, 1)}


def occ_80():
    """80% charge: 4 out of 5 spots taken on every floor (bays 1, 2, 3, 4 full; only bay 5 open)."""
    return {(fi, bi): "#FFC83B" for fi in range(6) for bi in range(4)}


def occ_100():
    """100% charge: all 5 bays across all 6 floors filled with golden ions."""
    return {(fi, bi): "#FFC83B" for fi in range(6) for bi in range(5)}


DESK_A = ((-0.12, -8.35, 6.05), (-0.08, -0.15, 0.72), 47, (505, 860))
DESK_B = ((-0.05, -8.50, 6.20), (-0.05, -0.15, 0.72), 48, (505, 860))
GARAGE_W = ((-2.05, -6.55, 3.65), (0.20, 0.0, 2.22), 50, (465, 835))
GARAGE_M = ((-1.90, -5.95, 3.45), (0.24, 0.0, 2.22), 49, (465, 835))
SHELF_CL = ((-1.65, -4.65, 2.95), (0.45, 0.0, 2.15), 47, (455, 810))
SPIKE_CL = ((-1.70, -4.15, 2.85), (-0.12, 0.0, 2.15), 46, (475, 810))

SHOTS = {}


def still(name):
    def deco(fn):
        SHOTS[name] = fn
        return fn
    return deco


# ── S01 · Hook ───────────────────────────────────────────────────────────────────────────
@still("key_B01.1_a")
def _(self):
    # Frame 0: Phone just plugged into 20W fast charger, racing through 30%
    add_env(self, *DESK_A, place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=30, fast_tail_red=False, header_sub="FAST CHARGING", variant=1),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=False, pitch_deg=28.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "14 MIN", "0% -> 80% FAST", accent="#36D6E7", bar_frac=0.38, variant=1),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "?? MIN", "80% -> 100%", accent="#FFD23F", bar_frac=0.0, variant=1),
    )


@still("key_B01.1_b")
def _(self):
    # Phone hits 80% in 36 MIN; how long should that tiny last 20% take? (Hero S01)
    add_env(self, *DESK_B, place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=80, fast_tail_red=False, header_sub="FIRST 80% DONE", variant=1),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=False, pitch_deg=28.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "0% -> 80% FAST", accent="#FFC83B", bar_frac=0.92, variant=1),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "?? MIN", "HOW LONG LEFT?", accent="#FFD23F", bar_frac=0.08, variant=1),
    )


@still("key_B01.2_a")
def _(self):
    # "You'd think just a few more minutes" -> right timer flashes 9 MIN? estimate
    add_env(self, *DESK_B, place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=80, fast_tail_red=False, header_sub="GUESS: ~9 MIN?", variant=1),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=False, pitch_deg=28.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "0% -> 80% FAST", accent="#FFC83B", bar_frac=0.92, variant=1),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "9 MIN?", "EXPECTED PACE", accent="#36D6E7", bar_frac=0.23, variant=1),
    )


@still("key_B01.2_b")
def _(self):
    # "Instead, that last 20 percent can take almost as long as the entire first 80" (34 MIN vs 36 MIN)
    add_env(self, *DESK_B, place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=100, fast_tail_red=True, header_sub="80-100% SLOW", variant=1),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=False, pitch_deg=28.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "0% -> 80% FAST", accent="#FFC83B", bar_frac=0.92, variant=1),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "34 MIN", "80% -> 100% SLOW", accent="#FF4B42", bar_frac=0.88, variant=1),
    )


# ── S02 · Inside the battery ─────────────────────────────────────────────────────────────
@still("key_B02.1_a")
def _(self):
    # "Even a bigger laptop charger won't speed up the end" -> 100W laptop brick swaps in, red port bottleneck
    add_env(self, *DESK_B, place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=80, fast_tail_red=True, header_sub="80% · TAPERING", variant=2),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=True, bottleneck_red=True, pitch_deg=24.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "100W BRICK", accent="#FFC83B", bar_frac=0.92, variant=2),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "34 MIN", "STILL SLOW!", accent="#FF4B42", bar_frac=0.88, variant=2),
    )


@still("key_B02.1_b")
def _(self):
    # Phone glass screen unlatches and lifts open as camera pushes in toward the battery bay
    add_env(self, (-0.15, -7.85, 5.55), (-0.12, -0.10, 0.78), 47, at=(495, 855), place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=80, lid_open=0.72, fast_tail_red=True, header_sub="OPENING CELL", variant=2),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=True, bottleneck_red=True, pitch_deg=24.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "0% -> 80% FAST", accent="#FFC83B", bar_frac=0.92, variant=2),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "34 MIN", "80% -> 100% SLOW", accent="#FF4B42", bar_frac=0.88, variant=2),
    )


@still("key_B02.2_a")
def _(self):
    # Inside the battery: carbon layers telescoping open into a multi-story garage
    add_env(self, (-2.10, -6.65, 3.70), (0.20, 0.0, 2.22), 50, at=(465, 835), place="cell")
    self.add(
        B.carbon_garage(
            occupied={},
            open_ring_color="#36D6E7",
            telemetry_title="CARBON ANODE",
            telemetry_val="CARBON LAYERS",
            telemetry_sub="STACKED SHELVES",
            telemetry_acc="#36D6E7",
            throttle_frac=0.45,
            throttle_col="#36D6E7",
            shelf_open_k=0.72,
            variant=2,
        )
    )


@still("key_B02.2_b")
def _(self):
    # Full 6-story carbon parking garage open with 30 glowing cyan hexagonal parking bays
    add_env(self, *GARAGE_W, place="cell")
    self.add(
        B.carbon_garage(
            occupied={},
            open_ring_color="#36D6E7",
            telemetry_title="CARBON ANODE",
            telemetry_val="30 OPEN BAYS",
            telemetry_sub="PARKING GARAGE",
            telemetry_acc="#36D6E7",
            throttle_frac=0.75,
            throttle_col="#36D6E7",
            shelf_open_k=1.0,
            variant=2,
        )
    )


@still("key_B02.3_a")
def _(self):
    # Golden lithium ions launch from the cathode wall and stream across the separator channel
    add_env(self, *GARAGE_W, place="cell")
    self.add(
        B.carbon_garage(
            occupied={(1, 0): "#FFC83B", (3, 0): "#FFC83B", (4, 0): "#FFC83B"},
            open_ring_color="#36D6E7",
            telemetry_title="CHARGING",
            telemetry_val="LITHIUM IONS",
            telemetry_sub="STREAMING ACROSS",
            telemetry_acc="#FFC83B",
            throttle_frac=0.88,
            throttle_col="#36D6E7",
            variant=2,
        ),
        B.free_ions([
            ((-1.05, -0.10, B.FLOOR_ZS[1] + 0.22), "#FFC83B"),
            ((-0.58, -0.12, B.FLOOR_ZS[2] + 0.24), "#FFC83B"),
            ((-0.92, -0.08, B.FLOOR_ZS[3] + 0.24), "#FFC83B"),
            ((-0.52, -0.12, B.FLOOR_ZS[4] + 0.22), "#FFC83B"),
            ((-0.75, -0.10, B.FLOOR_ZS[5] + 0.22), "#FFC83B"),
        ], radius=0.112),
    )


@still("key_B02.3_b")
def _(self):
    # Golden ions parking cleanly between the carbon layers (Hero S02)
    add_env(self, *GARAGE_M, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_mid_45(),
            open_ring_color="#36D6E7",
            telemetry_title="CHARGING",
            telemetry_val="IONS PARKING",
            telemetry_sub="BETWEEN CARBON LAYERS",
            telemetry_acc="#FFC83B",
            throttle_frac=0.88,
            throttle_col="#36D6E7",
            variant=2,
        ),
        B.free_ions([
            ((-0.55, -0.12, B.FLOOR_ZS[1] + 0.24), "#FFC83B"),
            (( 0.62, -0.08, B.FLOOR_ZS[2] + 0.32), "#FFC83B"),
            ((-0.48, -0.12, B.FLOOR_ZS[3] + 0.24), "#FFC83B"),
            (( 0.60, -0.08, B.FLOOR_ZS[4] + 0.32), "#FFC83B"),
        ], radius=0.108),
    )


# ── S03 · Empty vs crowded ───────────────────────────────────────────────────────────────
@still("key_B03.1_a")
def _(self):
    # At 10% empty: almost every spot is wide open, charger pushes ions at full speed
    add_env(self, *GARAGE_W, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_empty_10(),
            open_ring_color="#36D6E7",
            telemetry_title="10% CHARGE",
            telemetry_val="WIDE OPEN",
            telemetry_sub="FLOW: FULL SPEED",
            telemetry_acc="#36D6E7",
            throttle_frac=0.96,
            throttle_col="#36D6E7",
            variant=2,
        ),
        B.free_ions([
            ((-0.95, -0.10, B.FLOOR_ZS[0] + 0.22), "#FFC83B"),
            ((-0.62, -0.12, B.FLOOR_ZS[1] + 0.22), "#FFC83B"),
            ((-0.88, -0.10, B.FLOOR_ZS[2] + 0.22), "#FFC83B"),
            ((-0.58, -0.12, B.FLOOR_ZS[3] + 0.22), "#FFC83B"),
            ((-0.92, -0.10, B.FLOOR_ZS[4] + 0.22), "#FFC83B"),
            ((-0.60, -0.12, B.FLOOR_ZS[5] + 0.22), "#FFC83B"),
        ], radius=0.112),
    )


@still("key_B03.1_b")
def _(self):
    # Each ion slips straight into the very first open front-row spot it reaches
    add_env(self, *GARAGE_M, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_front_snap(),
            open_ring_color="#36D6E7",
            telemetry_title="25% CHARGE",
            telemetry_val="FRONT ROW SNAP",
            telemetry_sub="ZERO WAITING",
            telemetry_acc="#FFC83B",
            throttle_frac=0.96,
            throttle_col="#36D6E7",
            variant=2,
        ),
        B.free_ions([
            ((0.36, -0.06, B.FLOOR_ZS[1] + 0.28), "#FFC83B"),
            ((0.36, -0.06, B.FLOOR_ZS[3] + 0.28), "#FFC83B"),
        ], radius=0.105),
    )


@still("key_B03.2_a")
def _(self):
    # Approaching 80%: shelves filling up rapidly from front to back
    occ_60 = {(fi, bi): "#FFC83B" for fi in range(6) for bi in range(3)}
    add_env(self, *GARAGE_M, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_60,
            open_ring_color="#36D6E7",
            telemetry_title="60% -> 80%",
            telemetry_val="FILLING FAST",
            telemetry_sub="FRONT BAYS TAKEN",
            telemetry_acc="#FFD23F",
            throttle_frac=0.80,
            throttle_col="#FFD23F",
            variant=2,
        ),
        B.free_ions([
            ((1.15, -0.08, B.FLOOR_ZS[1] + 0.32), "#FFC83B"),
            ((1.15, -0.08, B.FLOOR_ZS[2] + 0.32), "#FFC83B"),
            ((1.15, -0.08, B.FLOOR_ZS[4] + 0.32), "#FFC83B"),
        ], radius=0.105),
    )


@still("key_B03.2_b")
def _(self):
    # At 80%: 4 out of 5 spots are already taken across every shelf
    add_env(self, *GARAGE_M, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="80% CHARGE",
            telemetry_val="4 / 5 FULL",
            telemetry_sub="FRONT CROWDED",
            telemetry_acc="#FF4B42",
            throttle_frac=0.62,
            throttle_col="#FFD23F",
            variant=2,
        )
    )


@still("key_B03.3_a")
def _(self):
    # Close-up on shelves L2..L4: new ion arriving at the front has to squeeze past the crowd (Hero S03)
    add_env(self, *SHELF_CL, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="CARBON ANODE",
            telemetry_val="80% · 4/5 FULL",
            telemetry_sub="SQUEEZING PAST CROWD",
            telemetry_acc="#FFD23F",
            throttle_frac=0.55,
            throttle_col="#FFD23F",
            variant=2,
        ),
        B.free_ions([
            ((0.16, -0.08, B.FLOOR_ZS[2] + 0.33), "#FFC83B"),
            ((0.60, -0.08, B.FLOOR_ZS[3] + 0.33), "#FFC83B"),
        ], radius=0.098),
    )


@still("key_B03.3_b")
def _(self):
    # Close-up: the squeezing ion reaches the single open spot (bay 5) deep in the back
    add_env(self, *SHELF_CL, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="CARBON ANODE",
            telemetry_val="80% · 4/5 FULL",
            telemetry_sub="DEEP IN THE BACK",
            telemetry_acc="#36D6E7",
            throttle_frac=0.45,
            throttle_col="#36D6E7",
            variant=2,
        ),
        B.free_ions([
            ((1.54,  0.00, B.FLOOR_ZS[2] + 0.25), "#FFC83B"),
            ((0.94, -0.08, B.FLOOR_ZS[3] + 0.33), "#FFC83B"),
        ], radius=0.098),
    )


# ── S04 · Why it has to slow down (spikes) ───────────────────────────────────────────────
@still("key_B04.1_a")
def _(self):
    # Charger tries to force ions in at full speed anyway (throttle pushed to red MAX)
    add_env(self, *SPIKE_CL, place="cell", warn_red=0.65)
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="OVER-CURRENT",
            telemetry_val="FORCE: MAX",
            telemetry_sub="FULL SPEED AT 80%",
            telemetry_acc="#FF4B42",
            throttle_frac=1.0,
            throttle_col="#FF4B42",
            variant=2,
        ),
        B.free_ions([
            ((-0.64, -0.18, B.FLOOR_ZS[1] + 0.22), "#FFC83B"),
            ((-0.58, -0.16, B.FLOOR_ZS[2] + 0.20), "#FFC83B"),
            ((-0.66, -0.22, B.FLOOR_ZS[2] + 0.36), "#FFC83B"),
            ((-0.56, -0.18, B.FLOOR_ZS[3] + 0.22), "#FFC83B"),
            ((-0.65, -0.20, B.FLOOR_ZS[3] + 0.38), "#FFC83B"),
            ((-0.60, -0.18, B.FLOOR_ZS[4] + 0.22), "#FFC83B"),
        ], radius=0.105),
    )


@still("key_B04.1_b")
def _(self):
    # Ions can't squeeze inside fast enough and jam in a dense pile-up along the outer front edge
    add_env(self, *SPIKE_CL, place="cell", warn_red=0.85)
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="OVER-CURRENT",
            telemetry_val="FRONT JAMMED",
            telemetry_sub="PILING UP OUTSIDE",
            telemetry_acc="#FF4B42",
            throttle_frac=1.0,
            throttle_col="#FF4B42",
            variant=2,
        ),
        B.free_ions([
            ((-0.48, -0.22, B.FLOOR_ZS[1] + 0.20), "#FFC83B"),
            ((-0.46, -0.24, B.FLOOR_ZS[2] + 0.16), "#FFC83B"),
            ((-0.52, -0.18, B.FLOOR_ZS[2] + 0.34), "#FFC83B"),
            ((-0.45, -0.24, B.FLOOR_ZS[3] + 0.16), "#FFC83B"),
            ((-0.50, -0.18, B.FLOOR_ZS[3] + 0.34), "#FFC83B"),
            ((-0.48, -0.22, B.FLOOR_ZS[4] + 0.20), "#FFC83B"),
        ], radius=0.106),
    )


@still("key_B04.2_a")
def _(self):
    # Piled-up ions on the outer carbon edge turn into raw lithium metal crusts and begin sprouting spikes
    add_env(self, *SPIKE_CL, place="cell", warn_red=0.90)
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="LITHIUM PLATING",
            telemetry_val="RAW METAL",
            telemetry_sub="OUTSIDE CARBON",
            telemetry_acc="#FF4B42",
            throttle_frac=1.0,
            throttle_col="#FF4B42",
            variant=2,
        ),
        B.dendrite_spikes(floors=(1, 2, 3, 4), growth=0.48, variant=2),
        B.free_ions([
            ((-0.56, -0.34, B.FLOOR_ZS[2] + 0.25), "#FFC83B"),
            ((-0.54, -0.34, B.FLOOR_ZS[3] + 0.25), "#FFC83B"),
        ], radius=0.105),
    )


@still("key_B04.2_b")
def _(self):
    # Full metallic silver dendrite spikes pierce across the channel to the separator (Hero S04)
    add_env(self, *SPIKE_CL, place="cell", warn_red=1.0)
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#36D6E7",
            telemetry_title="DENDRITE FAULT",
            telemetry_val="METAL SPIKES",
            telemetry_sub="CELL DAMAGED",
            telemetry_acc="#FF4B42",
            throttle_frac=1.0,
            throttle_col="#FF4B42",
            variant=2,
        ),
        B.dendrite_spikes(floors=(1, 2, 3, 4), growth=1.0, variant=2),
    )


# ── S05 · The trickle and the 80% rule ───────────────────────────────────────────────────
@still("key_B05.1_a")
def _(self):
    # Phone backs off the flow at 80% (throttle pulls down to safe green TRICKLE, spikes gone)
    add_env(self, *GARAGE_M, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_80(),
            open_ring_color="#52E07A",
            telemetry_title="80% TAPER",
            telemetry_val="FLOW: TRICKLE",
            telemetry_sub="BACKING OFF FLOW",
            telemetry_acc="#52E07A",
            throttle_frac=0.22,
            throttle_col="#52E07A",
            variant=2,
        ),
        B.free_ions([
            ((0.38, -0.08, B.FLOOR_ZS[2] + 0.33), "#FFC83B"),
            ((0.82, -0.08, B.FLOOR_ZS[4] + 0.33), "#FFC83B"),
        ], radius=0.098),
    )


@still("key_B05.1_b")
def _(self):
    # Gentle trickle of ions seats smoothly into the remaining column-5 back bays (Hero S05)
    occ_95 = dict(occ_80())
    for fi in (0, 1, 2, 4, 5):
        occ_95[(fi, 4)] = "#FFC83B"
    add_env(self, *GARAGE_M, place="cell")
    self.add(
        B.carbon_garage(
            occupied=occ_95,
            open_ring_color="#52E07A",
            telemetry_title="SAFE TRICKLE",
            telemetry_val="96% · SEATED",
            telemetry_sub="NO METAL SPIKES",
            telemetry_acc="#52E07A",
            throttle_frac=0.18,
            throttle_col="#52E07A",
            variant=2,
        ),
        B.free_ions([
            ((1.35, -0.06, B.FLOOR_ZS[3] + 0.30), "#FFC83B"),
        ], radius=0.098),
    )


@still("key_B05.2_a")
def _(self):
    # Pull back to the workbench: stopping at 80% saves wear on your battery (green 80% LIMIT badge)
    add_env(self, *DESK_B, place="desk")
    self.add(
        B.smartphone_dock(center=(-0.78, 0.05, 0.03), charge_pct=80, fast_tail_red=False, header_sub="80% LIMIT · LOW WEAR", variant=1),
        B.charger_and_cable(phone_center=(-0.78, 0.05, 0.03), laptop_brick=False, pulse_color="#52E07A", pitch_deg=28.0),
        B.oled_module((1.05, -0.85, 0.25), (1.50, 0.96, 0.54), "FIRST 80%", "36 MIN", "FAST & LOW WEAR", accent="#52E07A", bar_frac=0.92, variant=1),
        B.oled_module((1.05,  0.60, 0.25), (1.50, 0.96, 0.54), "LAST 20%",  "SKIPPED", "80% LIMIT ON", accent="#52E07A", bar_frac=0.0, variant=1),
    )


# B05.2_b loops seamlessly back into B01.1_a (frame 0)
SHOTS["key_B05.2_b"] = SHOTS["key_B01.1_a"]

HEROES = {
    "hero_s01": "key_B01.1_b",
    "hero_s02": "key_B02.3_b",
    "hero_s03": "key_B03.3_a",
    "hero_s04": "key_B04.2_b",
    "hero_s05": "key_B05.1_b",
}


def render(name: str):
    if name in HEROES:
        src = HERE / f"{HEROES[name]}.png"
        if not src.exists():
            render(HEROES[name])
        shutil.copy(src, HERE / f"{name}.png")
        print(name, flush=True)
        return
    build_fn = SHOTS[name]

    class Still(m.ThreeDScene):
        def construct(self):
            build_fn(self)
            self.wait(0.1)

    stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{name}.png")
    print(name, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or list(SHOTS) + list(HEROES):
        render(n)
