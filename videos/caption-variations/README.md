# Caption variations

Test captions on the 31 s "same pull" section of newton-moon. Watch `videos/compare.mp4` first,
then favourites full screen on a phone.

| Video | Code | What moves |
|---|---|---|
| 0_word_pop | code/word_pop.py | 3 big words spring up; spoken word gold, bigger, lifted |
| A_soft_pop | code/soft_pop.py | 3 words spring in gently; spoken word gold |
| B_word_build | code/word_build.py | words appear as spoken; key words gold |
| C_gliding_underline | code/gliding_underline.py | phrase slides up; gold line follows the voice |
| D_karaoke_fade | code/karaoke_fade.py | upcoming words dim, brighten when spoken |
| E_boxed_pop | code/boxed_pop.py | original boxed captions, more padding, whole box pops |
| F_glass_pop | code/glass_pop.py | boxed pop, smaller, see-through dark box, key words gold |

Re-render one style (from the workspace folder):

    .venv-gx/bin/python videos/caption-variations/code/boxed_pop.py

All of them side by side: run `code/compare.py`. Shared helpers are in `code/common.py`;
`source/` holds the caption-free video, audio and word timings.

**Chosen style (2026-11-25): F glass pop** is the caption style for videos from now on.
Built into the kit as an opt-in layer (kit/caption_layer.py); not applied to newton-moon.
