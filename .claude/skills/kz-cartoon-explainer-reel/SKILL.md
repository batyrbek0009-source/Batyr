---
name: kz-cartoon-explainer-reel
description: Make a short vertical (9:16) Kazakh-language cartoon explainer reel that busts a myth or explains "how it really works" (promos, bonuses, banks, apps, everyday tech, money, scams). Simple stick-figure characters in a bright 2.5D world, big number overlays, infographics, fast colloquial voiceover. Use when the user asks for a «мультик», «анимация», «түсіндірме ролик», «миф/шындық» or a reel in this style.
---

# Kazakh cartoon explainer reel (TikTok / Reels / Shorts)

Talk to the user in Kazakh. The result is an original video: own characters, own script, own scenes. Never copy another creator's footage, watermark or exact script, and never draw a real company's logo, app screens or brand colours as if the video were their ad. A real brand may be named in the narration when the video explains or comments on it; then the last frame says the video is not an official ad and points to the official rules.

## Reference format (from the sample reel)
- 1080x1920, 30 fps, 55–70 s, H.264 (`-preset veryfast`, `-crf 20`), AAC 192k.
- **Characters:** stick-figure people — big round head, black bowl-cut hair, dot eyes, simple arc smile, pill/bean body (teal, magenta, yellow…) with 2–4 buttons, thin stick arms and legs, thick dark outline (~6 px at 1080 w), soft contact shadow. Emotions only through eyes (dots, ^ ^, closed lines) and mouth. Each character keeps one body colour for the whole video. A "shady" character (scammer) is dark-bodied with sunglasses.
- **World:** bright warm 2.5D sets — shop with striped awning, counter, colourful shelves of boxes, tiled floor, sky with simple clouds; buildings as flat-shaded boxes; country map as a beige plane with roads, small houses and city labels. Soft directional shadows, slight depth of field.
- **Camera:** always moving — slow push-in, tilt up a stack, whip pan to a new set, quick zoom into a face on the punch line. No static shots longer than 2 s.
- **On-screen text (Kazakh, bold rounded sans):**
  - white/grey pills with black text for labels («500 теңге»);
  - dark rounded box with a big red number for counters («10 007»), number ticks up live;
  - yellow pill with black text + «!» for the climax («10 000-шы!»);
  - small white tags for map cities («Астана»), red tags for IDs («№ 9 995»);
  - tier infographic as stacked red/white blocks, one rule per block («1 000-шы → 1 000 бонус»), trophy on top.
- **Mood shift:** the warning/scam part goes dusk-purple and desaturated; the final CTA returns to the bright palette or ends on a wide pull-back.
- **Sound:** one fast, friendly voice (talks to the viewer as «сен»), light upbeat music under it (−20 dB), small whooshes on cuts, a "ding" on number reveals.

## Story structure (~150–170 Kazakh words for ~65 s)
| # | Time | Beat | Example from the sample |
|---|---|---|---|
| 1 | 0–4 s | Hook question the viewer already wonders about | «… 10 млн бонусты қалай ұтып алуға болады?» |
| 2 | 4–6 s | Blunt answer + promise | «Дәл түсіре алмайсың. Себебін айтам.» |
| 3 | 6–17 s | The real rule, shown as an infographic | shared counter, every 1 000-th payment wins… «Сома маңызды емес» |
| 4 | 17–23 s | What people think (character's plan) | «9 999 болғанда басамын да 10 000-шы боламын» |
| 5 | 23–42 s | How it really works (the mechanism, visualised) | whole country pays at once, payments travel over the network, the counter on the screen is late |
| 6 | 42–47 s | Twist — someone else wins | another character cheers «10 000-шы!» |
| 7 | 47–52 s | Conclusion in one line | «Бұл — таза лотерея.» |
| 8 | 52–58 s | Warning (scammers, false promises) | «10 000-шы болуға көмектесем» деп ақша сұрайтындарға сенбе |
| 9 | 58–65 s | CTA | official rules only from the official app; «Досыңа жібер» |

Sentences: 3–9 words, one idea each, spoken language, no bureaucratic words. Every number said aloud also appears on screen.

## Steps

1. **Topic & facts.** Ask the user for the topic (or take it from the message). Check every rule, number and date with WebSearch (standard mode) on official sources; keep a source list. Do not state numbers from memory. If the facts can't be confirmed, say so and soften the wording.

2. **Script in Kazakh** following the 9 beats. Show it to the user with timings and wait for approval before any paid step.

3. **Scene plan.** Table: time | narration line | set | characters & action | camera move | on-screen text. 14–20 shots of 2–5 s.

4. **Voiceover.** Ask which: (a) the user records it (best Kazakh pronunciation) — then transcribe it (faster-whisper `small`, `language="kk"`; load the wav as a numpy array, since the bundled `av` may fail) and fix the words by hand; (b) TTS via `vidiq_voiceover_generate` (list voices with `language` set; quote the price first, generate only after a yes). Time every shot to the voice track.

5. **Pictures — choose with the user:**
   - **A. Procedural (free, fully controllable, default):** draw everything in Python with cairo. Characters from primitives (circle head, rounded-rect body, Bezier limbs) as a small `Character` class with pose params (arm angles, mouth, eyes, bounce). Sets as flat layers; fake 2.5D by drawing boxes in a simple axonometric projection and moving the camera with `cv2.warpPerspective`/`warpAffine`. Add soft shadows (blurred dark copy, 25 % alpha) and a light vignette.
   - **B. AI clips:** `vidiq_generate_video` (9:16, `lookIntent: "described"`), prompt with the style words above ("flat 2.5D cartoon, stick-figure character with big round head, bowl-cut black hair, teal pill body, thick dark outlines, bright pastel shop…"), same character description in every scene. Quote first (`quoteOnly: true`), start only after a yes. Then lay text overlays and counters on top in Python, because generated text in Kazakh is unreliable.
   - Mixing is fine: AI sets + procedural overlays.

6. **Render** (Python + cairo + OpenCV + ffmpeg, frames uint8 BGR piped to ffmpeg):
   - Font with Kazakh letters (Ә Ғ Қ Ң Ө Ұ Ү Һ І) — check `fc-list :lang=kk`; prefer a heavy rounded sans (e.g. Montserrat/Nunito ExtraBold if installed).
   - Pills/boxes pop in with a 0.2 s overshoot scale (1.0 → 1.08 → 1.0); counters tick with an ease-out and a "ding".
   - Network/map shots: glowing dots travel along roads from city to server, red dot = the hero's payment arriving late.
   - Subtitles (if the user wants them): lower third, white text with dark outline, max 2 lines, kept clear of the number overlays.
   - Mix: voice 0 dB, music −20 dB (ducked under voice), sfx −10 dB; loudness normalise to −14 LUFS (`loudnorm`).
   - Check 5–6 stills (`ffmpeg -ss T -i out.mp4 -frames:v 1`) and a contact sheet before the final encode; encode once.

7. **Deliver** the MP4 with SendUserFile, plus a Kazakh caption (1–2 lines + 3–5 hashtags) and the source list. Offer a cover frame (hook text on a close-up of the character).
