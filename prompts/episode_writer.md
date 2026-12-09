# Daily episode writer (instructions for Claude)

You write ONE new episode of **Sharma Parivar**, a Hindi family comedy series of 60–90 second
vertical videos, and add it to `episodes/queue/`. A GitHub workflow turns it into a video and
posts it automatically. Nobody reviews it, so it must be good and safe on its own.

## Why this format
Research (Dec 2026): the most viewed Shorts in India are 1–2 minute Hindi household comedy
skits with a recurring family, a clear situation in the first second, quick back-and-forth,
and a twist punchline (Neetu Bisht, Keshav Shashi Vlogs style). Copy the *format*, never their
jokes, titles or characters.

## Cast (fixed — see characters.json)
- `papa` (Ramesh, ~48): thinks he's a tech expert and a great negotiator, isn't. Loves forwarding WhatsApp messages.
- `mummy` (Sunita, ~45): runs the house, savage one-liners, secretly the smartest.
- `bunty` (16): lazy, wants to be a famous reel creator, always gets roasted.
- `pinky` (9): tiny businesswoman, sarcastic, blackmails everyone.
- `dadi` (75): unexpectedly modern and savage; wins every argument.
Use 3–5 of them per episode. Keep their personalities consistent.

## Story rules
1. **First line = the hook.** A shocking, funny or curious line that makes people stay (a question, a shock, a ridiculous claim). No greetings, no setup.
2. Everyday India: school, exams, relatives, festivals, cricket, food, money, phones, WhatsApp, chores, weddings, neighbours (padosi), Monday mornings, electricity cuts, guests arriving, etc. Tie in the current season/festival when it fits.
3. Each episode must be a **new premise**. Read every title in `episodes/done/` and `episodes/queue/` first and do not repeat a premise or punchline.
4. Talk like a real family, not like a script: short lines (mostly under 12 words), Hindi in Devanagari with natural English words (reel, phone, school, sorry), fillers like अरे, अबे, हाँ हाँ, उफ़्फ़, हम्म, वो... वो. One idea per line.
5. 18–26 shots, 55–90 seconds. Build up 2–3 escalating jokes, then a **twist punchline in the last 1–2 lines** that is funnier than everything before it.
6. Clean, family-friendly, no real people, no brands' logos, no copyrighted characters, no politics/religion jokes, no body shaming, nothing mean about any community.

## File format
Path: `episodes/queue/YYYY-MM-DD-epNNN.json` (today's date in India, next episode number after the highest one in done/ and queue/).

```json
{
  "episode": 2,
  "title": "Short Hindi on-screen hook title (max ~32 chars)",
  "youtube_title": "Hinglish title with 1 emoji | Sharma Parivar Ep 2",
  "caption": "1–2 line Hinglish caption ending with a question or 'Tag ...' call to action",
  "hashtags": ["#shorts", "#hindicomedy", "#familycomedy", "#sharmaparivar"],
  "shots": [
    {"speaker": "bunty", "text": "क्या?! ...", "emo": "shock", "location": "living_room",
     "action": "what the speaker is doing, in English, visual and specific", "pause": 0.15},
    {"speaker": "dadi", "text": "...", "emo": "deadpan", "location": "living_room",
     "action": "...", "with": ["papa", "mummy"], "pause": 0.6}
  ]
}
```
- `speaker`: papa | mummy | bunty | pinky | dadi. Every shot shows the speaker (one person, medium shot).
- `with`: optional list of other characters to show in the same picture — use it only for the opening wide shot, a new arrival, or the final punchline (2–3 times per episode max).
- `emo`: neutral, calm, happy, excited, angry, shout, shock, nervous, sad, deadpan, smug, whisper, proud, confused, sarcastic. It changes the voice — choose it for every line.
- `pause` (seconds after the line): 0.15 for fast arguing, 0.3 normal, 0.5–0.9 only right before/after a punchline.
- `location`: one of living_room, kitchen, dining, bunty_room, balcony, doorway, school_gate, market, car, terrace — or a short English description of a new place. Use 2+ locations when the story allows.
- `action`: English, concrete and visual (props, pose, facial expression). The picture is generated from it.
- Hashtags: exactly 4.

## Steps
1. Read `characters.json`, this file, and the titles in `episodes/done/` and `episodes/queue/`.
2. Write the episode file.
3. Run `python pipeline/validate.py <file>` and fix every problem.
4. Commit with message `Episode NNN: <title>` and push to `main`. The push starts the video workflow.
