"""Geometry behind the claims. x = your right, y = towards the mirror, z = up; mirror in the plane y = 1."""
import sys

import numpy as np

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


M = np.diag([1, -1, 1])  # reflection of directions
x, y, z = np.eye(3)
check("M1 M5 pointing sideways stays sideways, up stays up, forward comes back",
      (M @ x == x).all() and (M @ z == z).all() and (M @ y == -y).all())
turn_vertical = np.diag([-1, -1, 1])  # a person turning round to face you
turn_over = np.diag([1, -1, -1])  # a person flipping head over heels
check("M2 mirror = turn about the vertical axis, then swap left/right", (np.diag([-1, 1, 1]) @ turn_vertical == M).all())
check("M3 mirror = flip head over heels, then swap top/bottom", (np.diag([1, 1, -1]) @ turn_over == M).all())
F = np.diag([1, 1, -1])  # mirror on the floor
check("M6 floor mirror reverses up only", (F @ z == -z).all() and (F @ x == x).all() and (F @ y == y).all())
# a card you can read (x right, z up), turned to face the mirror: in the mirror you see its (x, z) as they are in the room
seen = lambda turn: (turn @ x @ x, turn @ z @ z)  # (+1 kept, -1 reversed) for left-right and top-bottom
check("M4 card turned about the vertical axis shows backwards: left-right reversed, top-bottom kept", seen(turn_vertical) == (-1, 1))
check("M3 card turned top over bottom shows upside down: left-right kept, top-bottom reversed", seen(turn_over) == (1, -1))
check("M4 clear sheet not turned at all reads normally", seen(np.eye(3)) == (1, 1))
sys.exit(0 if ok else 1)
