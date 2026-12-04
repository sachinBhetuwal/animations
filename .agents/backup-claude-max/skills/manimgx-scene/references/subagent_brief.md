# Scene subagent brief (copy, fill the <>, send)

You are writing one scene of a 9:16 math Short in the ManimGX 0.1.1 workspace
`/home/sachin/Projects/animations`.
Python: `~/.local/share/uv/tools/manimgx/bin/python`.
Use paths from the workspace root. Do not edit `kit/`, other scene files, `script.md`, or `look.py`.

**Scene:** `videos/<slug>/scenes/<sNN_name>.py`, class `<SNNName>(ks.<Short2D|Short3D>)`.
**Starts from:** `self.load_state("<PrevClass>")` = <values>; ends with `self.save_state(<values>)`.
**Beats** (one animation per [span]):
<paste the beats' VO lines from script.md>
**Shots:** <paste the matching board/shots.yaml entries>
**Look:** `videos/<slug>/look.py`; shared objects in `scenes/common.py` (<what to reuse/add>).
**Decisions to respect:** <paste the relevant decisions.md lines>.
**Read first:** `.agents/skills/manimgx-scene/SKILL.md` and `references/pitfalls.md`
(+ `.agents/skills/manimgx-3d/SKILL.md` for 3D).

Loop until clean (render/inspect only when told the GPU is free, never in parallel with
another render; on Linux, always wrap under a memory cap — `7G`/`3G` with other apps open, `9G`/`4G` when dedicated):

```bash
# Linux (Fedora):
VID_PROFILE=draft systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
  ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect videos/<slug>/scenes/<file>.py <Class> -o videos/<slug>/build/inspect/<sNN>.png
```

Open every storyboard PNG (`read_file`) and compare with the shots. Fix layout flags, mistimed spans,
objects visible too early, things under the caption band or the right-hand rail.

**Return:** the scene file path, the inspect PNG paths, the inspect exit code and any remaining
flags with why they are acceptable, and a 5-line summary of what each span shows. Note any new
ManimGX/kit friction for `NOTES.md`.
