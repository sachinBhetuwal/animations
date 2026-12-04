"""One Gemini Puck request for the new closing question only -> sound/audition/Puck_ending/take.wav"""
import base64, json, urllib.request
from pathlib import Path
import numpy as np
from kit import gemini_voice as G
from kit.narrate import write_wav

D = Path(__file__).resolve().parent / "audition" / "Puck_ending"
TEXT = ("Then tell me: same water, same ball. <short pause> Which glass is heavier, the one where the ping-pong ball "
        "is tied down by a thread, or the one where it just floats free?")
STYLE = ("A friendly, curious YouTube Shorts creator telling a friend something surprising they just found out. "
         "Warm and lively, at a NORMAL, relaxed conversational speed, about 180 words a minute. "
         "This is the closing question of the video, a playful challenge, left hanging at the end. "
         "Read every word exactly as written, nothing added or skipped.")
D.mkdir(parents=True, exist_ok=True)
if not (D / "response.json").exists():
    body = {"contents": [{"role": "user", "parts": [{"text": TEXT, "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Puck"}}}}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()})
    with urllib.request.urlopen(req, timeout=300) as r:
        (D / "response.json").write_bytes(r.read())
data = json.loads((D / "response.json").read_text())
x = np.concatenate([G._to48k(base64.b64decode(p["inlineData"]["data"]))
                    for p in data["candidates"][0]["content"]["parts"] if "inlineData" in p])
write_wav(D / "take.wav", x)
tokens = [w for w in TEXT.replace("<short pause>", " ").split()]
spans = G.vosk_align(tokens, x)
words, last = [], 0.0
for t, s in zip(tokens, spans):
    a, b = (s[0], s[1]) if s else (last, last + 0.2)
    words.append([t, round(a, 3), round(b, 3)]); last = b
(D / "words.json").write_text(json.dumps(words))
print(len(x) / 48000, "s")
print("heard:", " ".join(w for w, _, _ in G.recognise(x)))
print(words)
