# NOTES: beaker-scale (pipeline friction)

## Design
- [plan] Take a hand action from what the line means (pulling yourself up = a hard two-fist grab), not from how one handles the object.
- [plan] Hands holding things: check which side the thumbs are on and show the contact (a coil, a pinch seen from the front); a thread that only ends at a fingertip reads as floating.
- [plan] Scissors cutting a hanging thread: hold them level around it (world.scissors flat=True), not in the camera plane.
- [manimgx] A SunLight is shadowed by an inward backdrop dome: use SpotLights inside it.
- [manimgx] Window-bar occluders put hard stripes on hands and through water: paint the pane pattern on a see-through quad just above the table instead (world.pane_shadows).
- [plan] board/stills.sh renders any class list; LIGHT=<preset>, STILL_SIZE, OUT for tests. All 30 stills: about 4 min.
- [env] No Blender on this machine; the hand is MakeHuman's mesh posed in numpy (hand.py).

