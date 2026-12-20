---
name: kz-history-story-video
description: Make a vertical (9:16) Kazakh-language history story video about a historical figure, khan, battle or era: gold title + years header, AI-illustrated 16:9 scenes with slow zoom, old-parchment campaign maps, Kazakh voiceover and burned-in subtitles. Use for requests like «Әмір Темір туралы видео», «тарихи видео жаса», «осындай видео жаса» with a history reference.
---

# Kazakh history story video (TikTok / Reels / Shorts)

Talk to the user in Kazakh. The video is original: own script, own generated pictures.
Never copy another creator's watermark, handle, script or frames.

## Look (from the reference video)
- 1080×1920, 30 fps, 60–90 s.
- Background: the current picture blurred and darkened to fill the whole frame.
- Header (upper third): person/event name in **gold uppercase** (Inter ExtraBold, letter-spaced, #D69642) and a white years line under it, e.g. «ӘМІР ТЕМІР / 1336–1405». It stays the whole video.
- Middle: one 16:9 illustration across the full width, slow Ken Burns zoom or pan, soft 0.35 s crossfade between scenes. A new picture every 3–5 s.
- Pictures: detailed digital painting, Central Asian history, rich costumes (fur hats, embroidered robes, yurts, banners), warm cinematic light. Dramatic beats get red sky and smoke.
- Maps: aged parchment map in the same 16:9 band, title plaque at the top («ДЕШТІ ҚЫПШАҚ · 1391», «ЖОРЫҚТАР»), small legend, blue route line with arrows, cities labelled, round portrait medallions of the rivals.
- Optional big label over a picture: place + year («ИСФАХАН · 1387»).
- Subtitles under the picture: white bold, 2–4 words at a time, synced to the voice; **every line starts with a medium dash «– »** (`"dash": true`).
- Mark the post as AI-generated when publishing (platform rule).

## Steps
1. **Topic and facts.** Ask who/what and the target length if not given. Research with WebSearch: dates, key events, places, 1–2 surprising facts (e.g. a stone inscription, a museum object). Keep each fact with its source. No dates or numbers from memory.
2. **Script in Kazakh**, short sentences, ~2.3 words per second (70 s ≈ 160 words):
   - Hook (first 3 s): a striking claim or question about the person.
   - Story in time order, one event per sentence; name places so they can be shown on a map.
   - Ending: the price / legacy + a question to the viewer to comment.
   Show the script and the source list to the user and wait for approval.
3. **Scene list** (table): # | narration line | picture prompt or map | move (in/out/left/right) | label. 15–22 scenes. Keep each character described identically in every prompt (age, beard, helmet, robe colour) so they look the same.
4. **Pictures.** Generate 16:9 images with an available image tool (e.g. vidIQ `vidiq_image_generate`, Canva `generate-image`), or use pictures the user sends. Append to every prompt:
   `detailed digital painting, Central Asian medieval history, cinematic warm light, rich textures, 16:9, no text`.
   Maps: prompt for «aged parchment map of Central Asia, Caspian and Aral seas, no labels», then draw the route, city names and plaque yourself (Pillow) so the Kazakh spelling is correct. Tell the user the image price before generating; save to `img/NN.png`.
5. **Voiceover.** Ask: (a) the user records it (best Kazakh); or (b) TTS — `vidiq_voiceover_list_voices` with language `kk`, then `vidiq_voiceover_generate` with `scriptLines` (one line per subtitle chunk or sentence) so each line gets `startSeconds`. Quote the price first (`quoteOnly`).
6. **Timing.** Build `plan.json` (format in `scripts/render.py` docstring): scene start/end and subtitle chunks from the voice timings. For a user recording without timings, cut the script into 2–4 word chunks and spread them over each sentence by word count, then check a few points by ear (`ffmpeg -ss T -t 3`).
7. **Render:**
   `python3 .claude/skills/kz-history-story-video/scripts/render.py plan.json out.mp4`
   (Pillow + numpy + ffmpeg; Inter fonts have all Kazakh letters Ә Ғ Қ Ң Ө Ұ Ү Һ І.) Optional quiet music via `"music"` (−18 dB under the voice). Check 4–5 stills (`ffmpeg -ss T -i out.mp4 -frames:v 1 s.png`) before sending.
8. **Deliver** the MP4 with SendUserFile, plus a Kazakh caption with 3–5 hashtags and the source list.
