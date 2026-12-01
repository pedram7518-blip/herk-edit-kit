---
name: commentary-formula
description: The commentary/reaction video formula, reverse-engineered from a top drama-commentary channel's best 30 days. Use when making a reaction or commentary video on someone else's clip, when packaging one (title, thumbnail), or when asked for "the commentary formula". Covers topic choice, the cold-open → clip/react loop structure, graphics and punch-ins, the side-strip thumbnail, title patterns, posing for thumbnails, and what to avoid. Pairs with edit-video for the actual cut.
---

# Commentary formula

Reverse-engineered from a 2.2M-subscriber reaction/commentary channel (22 uploads over 30 days,
median ~470K views). Top videos were compared with the weakest ones on views, thumbnails and
transcripts, then the formula was applied end to end on a real edit (a reaction to a psychologist's
"love people like cats" short). Views stood in for CTR; real CTR and retention were not available.

Use `edit-video` and its stage skills for the cut itself. This skill decides **what** the video,
thumbnail and title should be.

## 1 · Topic

- Best: drama about creators people already know, or gender/dating conflict, posted within 24–72 h.
- Straight news gets more likes per view but reaches fewer people.
- If the original creator is not famous, lead with **what they said**, not who they are.
- Ask whether the user wants the original creator named. If not, never put the name in graphics,
  title or description, and refer to them by role ("psychologist", "streamer").

## 2 · Video structure

1. **Cold open, 0–6 s.** The single most shocking or funniest line, ideally the creator's own
   comeback, with a hard punch-in and no intro. (Example: "It's just one tiny problem… they're not
   f***ing cats.")
2. **Hook clip.** The original's main claim, right after a quick white-flash cut.
3. **Catch-up, about 10 s.** Who is saying this and what they're arguing.
4. **Clip → react loop** for most of the runtime. Keep clips 8–25 s. Each reaction mixes a joke,
   a personal story and a bigger point.
5. **Escalation mid-video.** New evidence or the original's own recap, so it builds instead of repeats.
6. **Thesis moment.** One full-screen card for the creator's main reframe (e.g. "Love without
   ~~attachment~~ ownership").
7. **The divisive take** near the end ("it's probably a way to sell his services"); it drives comments.
8. **Cold ending.** End on a punchline, prediction or the last strong line. No outro, no subscribe ask.

Target runtime: 6–20 min. Cut stutters, fillers and doubled words. **Keep** intentional echoes and
callbacks (e.g. "I also like cats, but I do not understand them" answering the original's "I like
cats because I understand them"); the cut-mistakes detector flags those as retakes.

## 3 · Graphics layer

Goal: something new roughly every 15–30 s, tied to a spoken word, never decoration.

| Device | When | Notes |
|---|---|---|
| Punch-in zoom | Every strong line, joke or aside | Animate a non-timed wrapper, scale 1.1–1.22, origin on the face |
| Kinetic text slam | Cold open | Dark text on a light wall, accent word huge, short shake + thud |
| Glass card | A topic span (10–30 s) | Lives in empty space beside the speaker (usually the left wall), never over a face |
| Build-up list / scorecard | Speaker lists things or judges the analogy | Items enter on the spoken word, ✓ green / ✕ red |
| Comparison table | "X vs Y" reasoning | e.g. Cat vs Partner: boundaries / expectations / compromise |
| Diagram | Cause → effect, funnel, assumptions graph | Lines grow from the centre node; turn red on the payoff word |
| Stamp | Contradiction | e.g. "REJECTED" over a "premium" spec card on the punchline |
| Motif gag | Literal callbacks to the topic | Paw prints, claw slashes, a silhouette walking off, "?" pops |
| Thesis takeover | Once per video | Full frame, strike-through then replacement word |

- Use hand-built flat SVG motifs only, no stock icons, and keep one accent colour per card.
- **Sound:** whoosh on entrances, pop on stickers, tick on ✓, buzz on ✕, thud on slams. Synthesize
  SFX with ffmpeg rather than reusing unlicensed samples. Mix under the voice: set thud near 0.15–0.18,
  everything else 0.13–0.36, then measure. A thud at 0.5 was about 3× the voice.
- HyperFrames gotcha: an SVG element with `class="clip"` is **not** hidden outside its window. Wrap it
  in a timed `<div class="clip">`.

## 4 · Thumbnail

Layout, used in 21 of the 22 videos:

- **Left strip:** the creator's face. The channel used 20–25% of the width. 24–33% works when the face
  needs room (profile shots, a user asking for more face), but don't go wider.
- **Right side:** the subject, a recognizable person looking into the lens with strong emotion,
  mid-speech or pointing. Add a visual cue to the context (diplomas behind a "doctor", a mic, a mugshot).
- **No text, no arrows, no circles.** The worst performer in the sample was the one with red circles.
- A thin dark divider between the two halves, plus a slight saturation/contrast/sharpen grade.
- **Side-eye must point at the subject.** If the creator looks away from the subject, mirror the strip.
- Weak thumbnails had no human subject, a famous face unrelated to the drama, or a low-energy selfie.

Build it with `scripts/make-thumbnail.py` (see the end of this file).

### Getting a good face

- Pull frames from the 4K raw, not the edited export, and handle the rotation flag (`ffprobe` the
  `displaymatrix`). Sample every 3 s, shortlist frames, then take the sharpest frame within ±1.5 s.
- Prefer frames with no screen glare on glasses; at thumbnail size glare kills the eyes.
- Or have the creator shoot stills. Setup: lens at eye level, arm's length, light in front, screen off.
  Expressions to shoot, in burst mode:
  1. "What?!": brows max, eyes wide, jaw dropped. This one is best for CTR.
  2. Skeptical side-eye: head turned toward where the subject will be, one brow up.
  3. Unimpressed: flat brows, lids half down, straight mouth.
  4. Smirk: one mouth corner up.
  5. Disgusted: nose scrunched, upper lip up.
  6. Laughing in disbelief.

## 5 · Title patterns

The thumbnail shows **who** and **how you feel**; the title gives **what was said or done**. Never
repeat each other. Keep it under about 60 characters.

| Pattern | Channel example (views) | Applied example |
|---|---|---|
| Quote + CAPS comeback | "My Events Are Filled With Women… WHERE ARE THE MEN???" (724K) | "Treat People Like Cats"… THEY'RE NOT CATS |
| Who + did what + "…" + turn | H3 Employee Gets Fired Live… Starts Exposing Everybody! (921K) | Psychologist Says Love People Like Cats… There's One Problem |
| Provocative equation/statement | Dating Shows = S*x Work (566K) | "Good Milk" Won't Save Your Relationship |
| First-person, deadpan | Ive Been Disrespecting My Husband All These Years (542K) | Just Put Out Good Milk And They'll Come Back |
| Two-word mystery (needs a self-explaining thumbnail) | The End. (715K) | They're Not Cats. |
| Matchup | 20 Obese Vs 1 Fitness Expert (677K) | (debate formats only) |

- Name-led titles only win when the name is already famous drama.
- Never invent drama the video doesn't contain ("…Gets Destroyed", "…Has Women Furious").
- A/B test two patterns with YouTube Test & Compare: usually quote-comeback vs. who-did-what.

## 6 · Checklist

- [ ] Cold open is the strongest line, in the first 6 s
- [ ] Every clip is followed by a reaction; nothing is shown without a take
- [ ] One graphic beat or punch-in about every 15–30 s, each anchored to a transcript word
- [ ] No graphic covers a face; the original creator is named only if the user agreed
- [ ] SFX mixed under the voice (measure the residual against the source audio)
- [ ] Ends cold on a strong line
- [ ] Thumbnail: face strip toward the subject, subject making eye contact, no text
- [ ] Title follows one pattern, under 60 chars, claims only what's in the video

## Thumbnail script

```bash
python3 .agents/skills/commentary-formula/scripts/make-thumbnail.py \
  --host host.jpg --host-box 2355,600,1560 [--mirror-host] \
  --subject subject.jpg --subject-box 48,190,1060 \
  --strip 0.24 --out video-projects/<slug>/renders/thumbnail
```

- `--host-box cx,y0,y1`: the horizontal centre and top/bottom of the face crop (the width follows from
  the strip ratio). Start with forehead-to-chin.
- `--subject-box x,y,h`: the subject crop's left, top and height (the width follows from the remaining frame).
- Writes `<out>.jpg` (1280×720) and `<out>-1920.jpg`. Find coordinates by overlaying a grid on the
  source frame first; guessing from a downscaled preview misses by hundreds of pixels.
