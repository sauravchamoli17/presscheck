# Presscheck: a skill that makes AI agents look at their own design work

**Ask for a poster, a landing page, an app screen or a social graphic. The agent finds an idea, makes the picture itself, sets the type to it, then opens the finished render and corrects what it sees.**

![Four designs made with Presscheck: a loaf in front of a pink door, a linocut blackbird, a hiking boot sole with a path of salt, and a bicycle wheel whose spokes are book pages](docs/hero.webp)

- **An idea first.** The agent writes down the obvious answers, then looks for a picture that tells one of your facts by itself.
- **Pictures without an image service.** Two small tools come with it. One treats photos with 35 operations you chain: halftone, gradient map, fluted glass, grain, cut-outs. The other is a tiny photo studio that renders objects with real light, glass, metal and shadow from a few lines of code.
- **A press check.** Every design is rendered, measured (contrast, overlaps, overflow, missing fonts) and then looked at, full size, against twelve questions. The agent has to fix the worst answer and look again.
- **Range, not a house style.** 30 looks to choose from by subject, and a list of the defaults that make work look generated.
- **Nothing else to install.** Python 3.9 or newer and the Chrome you already have. No API key, no packages, nothing leaves your computer. The example pages load their fonts from Google.

## Same brief, with and without

![Four briefs designed by Claude Sonnet 5.6 alone and with Presscheck](docs/sonnet.webp)

Blind scores by AI judges, out of 40:

| Model | Alone | With Presscheck |
|---|---|---|
| Claude Sonnet 5.6, 4 briefs | 28.9 | **33.3**, preferred in all 8 judgements |
| Claude Opus 5.6, 16 briefs | 31.9 | 31.4, no real difference |

So it lifts the smaller model clearly. The largest model is already about as good on its own; there the skill gives you a method to steer and a check of the result, not a higher score. [All rounds, pictures and the limits of the test](docs/benchmark.md).

![Five more designs: Solar Maximum, A Short History of Shade, a laundry app, a ferry app, Moth Night](docs/more.webp)

Every design shown here made with the skill is in [`examples/`](examples), as a page you can open. Several of their pictures were rendered with Blender, which the skill uses if it is installed.

## Install

**Claude Code**

```
/plugin marketplace add sauravchamoli17/presscheck
/plugin install presscheck@presscheck
```

**Claude app.** Download `presscheck.zip` from the releases page and upload it under Settings, in the Skills section. Code execution has to be on.

**Codex, Cursor and other agents that read skills**

```bash
npx skills add sauravchamoli17/presscheck
```

## Use it

One or two lines are enough. Say what it is for and give the facts:

> Poster, 1080 × 1350, for a talk called "Solar Maximum" on 11 March at the Old Observatory. Use sun.jpg.

> This landing page looks generic. Keep the text, fix the design.

Then talk to it like a designer: *"the title could be braver"*, *"I see the button first, I should see the boat"*.

## The tools on their own

```bash
python3 skills/presscheck/scripts/pc.py treat photo.jpg out.png "mono; levels 30 225; halftone 9 35 #1d2f6f #f2ead8; misprint 2"
```

```bash
python3 skills/presscheck/scripts/pc.py scene skills/presscheck/references/scenes/bottle.glsl bottle.png --size 1200x1400 --behind '#E9B7A8'
```

```bash
python3 skills/presscheck/scripts/pc.py proof page.html --size 1440x900
```

Made by the studio alone, from the three scene files in the guide:

![A pear, a glass bottle and a vase](docs/studio.webp)

## What is inside

| File | Holds |
|---|---|
| `SKILL.md` | the workflow, short enough to read every time |
| `references/` | looks, colour, type, pictures, sheets, pages, screens, motion, defaults: opened only when needed |
| `scripts/pc.py` | the tools |
| `tests/` | runs every tool and every recipe in the guide |

## Limits

- Designs were made and judged on a Mac. The tools' tests also pass on Linux (Ubuntu). Windows is written for, but nobody has run it there yet.
- The studio is good at objects. It is not the way to make people, animals or whole streets.
- Animals, people and large scenes in the examples were drawn in canvas or rendered in Blender, not in the built-in studio.
- It is slow: 6 to 25 minutes per design in the one-line test, against about 3 without it.
- Taste still differs. If the first idea is not yours, say which part and ask for another.

## Where the principles come from

Many of them were learned from the Shorts of [Charles Liu (@charles.unemployed)](https://www.youtube.com/@charles.unemployed), which explain one design idea at a time in under a minute. The wording, the tools and the mistakes here are mine; they did not take part in this and do not endorse it. They also publish [their own skill collection](https://github.com/LemonFace0309/charles-skills), which is much larger. More in [CREDITS.md](CREDITS.md).

MIT licence.
