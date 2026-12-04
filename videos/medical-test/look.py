"""medical-test look: "light studio". A lavender table lit from the upper left; a real 3D phone, paper cards, 3D people.

Colour meaning (kept all video): steel blue = a healthy person; coral red = truly has it (also a white
ring, so it reads without colour); amber = holds a positive result; dim = cleared.
Lettering: every word and number outside the captions is printed on the video's own objects: the phone
screen, and paper cards lying on the table.
"""
from kit.look import CaptionStyle, Look

LOOK = Look(
    name="light-studio", background="#C6C0EC",
    primary="#4D7FB5", secondary="#E0343A", accent="#FF9A0E", highlight="#161B26", muted="#6B7280", text="#161B26",
    quantities={"healthy": "#4D7FB5", "sick": "#E0343A", "positive": "#FF9A0E"},
    font="Inter",
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={"paper": "#F4EFE3", "ink": "#1B2230", "cleared": "#33404F"},
)
