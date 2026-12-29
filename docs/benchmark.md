# How it was tested, and what came out

## Whole websites, app flows and redesigns (version 1.1)

Plain briefs of a few lines, same model with and without the skill. A script photographed every screen, desktop and phone, and shuffled the two sides under letters. Two fresh AI judges per pair, with the letters swapped, scored idea, craft, picture, the whole piece and clarity, 1 to 10 each, 50 in all.

| Model | Job | With Presscheck | Alone |
|---|---|---|---|
| Opus 5.6 | website, sauna workshop | **38, 39** | 30, 33 |
| Opus 5.6 | app, five screens, tool lending | **40, 39** | 36, 35 |
| Opus 5.6 | redesign, physiotherapy page | **39, 39** | 30, 32 |
| Opus 5.6 | app, five screens, medicines | **42, 43** | 33, 33 |
| Opus 5.6 | redesign, invoice app | **39, 40** | 28, 30 |
| Opus 5.6 | website, adult swimming lessons | **40, 41** | 31, 35 |
| Sonnet 5.6 | website, swimming school | **38, 38** | 25, 25 |
| Sonnet 5.6 | app, five screens, medicines | **39, 39** | 24, 24 |
| Sonnet 5.6 | redesign, invoice app | **35, 35** | 24, 26 |

**All judges preferred the Presscheck side, on both models.** On single pictures Opus gained nothing from the skill (below); on whole pieces it does. The judges gave the same reason each time: one idea that has a different job on every screen, where the other side had a good first screen and then a template.

What the winners were still marked down for: parts of a headline covered, a date control that is hard to use, long empty stretches, a product shown with grey bars instead of words, big figures set too tight, shoes standing on the price, a name in the last picture cropped on the phone. Each became a rule or a check in the skill afterwards.

![Sonnet 5.6, alone and with Presscheck](whole-sonnet.webp)

![Opus 5.6, first round, alone and with Presscheck](whole-opus.webp)

![Opus 5.6, second round, alone and with Presscheck](whole-opus-2.webp)

**Limits.** One run per job and side. The judges are AI, from the same family as the designer. The skill was edited between the jobs, so this measures its development, not one frozen version. It is slower: 3 to 7 minutes on Sonnet against about 1, and 16 to 35 on Opus against 3 to 10. Most of the Opus pictures were rendered in Blender.

## Single pictures (version 1.0)

Same brief, same model, with and without the skill. The designs were rendered, shuffled under letters, and scored by two fresh AI judges per round that did not know who made what: idea, craft, picture, clarity, 1 to 10 each, 40 in all.

| Round | Briefs | Presscheck | Claude alone | Charles Liu's skills | Anthropic frontend-design |
|---|---|---|---|---|---|
| 1, first draft of the skill | page, poster, app, social | **33.2** | 31.9 | 29.5 | 28.4 |
| 2, new briefs | cover, page, square, poster, app | 30.4 | **32.3** | 31.5 (three briefs) | not run |
| 3, new briefs, after the second revision | page, poster, app, cover | 31.3 | 31.6 | not run | not run |
| 4, **one-line prompts** | page, poster, app | 30.7 | **31.8** | not run | not run |
| 5, detailed briefs, **smaller model** | page, poster, app, square | **33.3** | 28.9 | not run | not run |

Rounds 1 to 4 used Claude Opus 5.6, round 5 Claude Sonnet 5.6. The briefs of rounds 1, 2, 3 and 5 asked both sides for outstanding work and told both to render and look at it. Round 4 gave a plain sentence and nothing else.

**Read it like this**

- **On Sonnet 5.6 it helps clearly.** Both judges preferred the Presscheck design in all four briefs, by 2 to 9 points.
- **On Opus 5.6 it does not raise the score**: 31.4 against 31.9 over all 32 scores, with one-line prompts too (three first places each). A difference of one or two points between two designs is noise.
- Wins were clear when the picture was strong and said something about the client. Losses came from beautiful pictures that said nothing, small dates, and render faults. Round 2 led to the present rules about facts in the picture, the size of dates, and close-ups. In round 4 the poster showed the 8 of 8 March only as two records, and both judges marked it down for that; the rule against it was added afterwards and has not been tested in a new round.
- "Claude alone" is a high bar here. It found and scripted the Blender on the test computer without being told.

**Limits of the test**

- It is slower: in round 4 the runs took 6, 22 and 25 minutes with the skill and about 3 minutes without. Several 3D renders were sharing one graphics chip at the time.
- One run per brief and condition. Judges were AI, from the same family as the designer. No professional designer has scored these yet.
- The other two skills were followed as text only. Their scripts and image generation were not run, and their extra review rounds were skipped, so this is not a verdict on them.
- Some example sentences in the skill were close to one brief in round 3 (free places shown as empty places). Claude alone had the same idea without them. They have been changed since.
- Many of the pictures, in rounds 2 and 3 on both sides, were made with Blender, which happened to be installed. In round 5 the Presscheck page and poster were drawn without it, the app screen and square with it.

## The pictures

Round 5, Sonnet 5.6:

![Round 5](sonnet.webp)

Round 4, one-line prompts, Opus 5.6:

![Round 4](one-line.webp)

Round 3, detailed briefs, Opus 5.6:

![Round 3](comparison.webp)
