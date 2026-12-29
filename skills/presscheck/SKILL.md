---
name: presscheck
description: Art direction for visual work made in code, with a forced look at the rendered picture. Use for a website, landing page, app or app flow, redesign, poster, flyer, cover, social graphic, app store screenshots or hero image that has to look outstanding, and when a design looks flat, generic or AI-made. Also makes the pictures (photo treatments, studio-style 3D objects) with no image service.
---

# Presscheck

A press check is when the designer stands at the press, looks at the printed sheet and corrects it before the run. Work the same way: decide on paper, make the picture, set the type, then judge the render, never the code.

`PC` below stands for `python3 <this skill's folder>/scripts/pc.py`; write it out, or define a function `PC() { python3 …/pc.py "$@"; }` (a variable fails in zsh). It needs Python 3.9 and a Chrome, Chromium or Edge; `PC --help` lists the commands.

## 1. Read the job

Write down, in one line each:
- **Reader and place.** Who sees it, how far away, for how long.
- **First thing.** What must be seen first. One thing.
- **World.** Ten physical things that belong to this subject: materials, tools, light, marks, printed matter, places. Colour, texture, type and motion come from this list.
- **Given.** Words, brand, pictures, sizes. A given brand or design system wins over everything below. Never invent numbers, quotes, awards, coordinates or customers; if a slot needs a fact you do not have, remove the slot or label it an example.

## 2. Have an idea

The best picture **tells one of the brief's facts by itself**: the number is something you can count in it, the hour is where its light falls, the material is what the title is made of. It needs that brief, so nobody else has it, and it helps the reader as well as pleasing them.

1. List the brief's facts: counts, times, places, what to bring, what changes, who it is for, what the name means.
2. Write down the **obvious answers**: the picture, colour and typeface anyone would reach for. Do not use them as they are.
3. Write five ideas. Each joins one fact (or two) with one thing from the World list, so that taking the fact out would break the picture. Change the viewpoint, scale or moment between them; do not restyle one idea.
4. Score each: does the picture say a fact without words? Would it fit another client (then drop it)? Does a stranger get it in two seconds? Can you make it look right with the tools you have? Take the best total, not the strangest. A fact told by the picture is still printed in words: a date nobody decodes is a missing date.
5. Say the idea in one sentence in your reply before you build.

## 3. Plan the sheet

- **Look.** Choose one from the subject, not from habit → `references/looks.md`.
- **Focus.** The first thing takes 40–80% of the sheet or first screen, and is usually cropped by an edge.
- **Second reading.** What the reader must act on (when, where, price, the button) comes next, clearly larger than the rest and readable at arm's length. Only then the small print.
- **Depth.** Picture and type share the space: the subject passes in front of a letter, breaks a frame, casts a shadow on the page. Order: ground, title, subject, small print.
- **Colour.** Two quiet colours, one loud one. The loud one belongs to the subject, with one echo at most → `references/colour.md`.
- **Type.** One display voice, one quiet one → `references/type.md`.
- **Kind of work.** Poster, cover, social: `references/sheets.md`. Website: `references/pages.md`. App screen, components, store screenshots: `references/screens.md`. Anything that moves or reacts: `references/motion.md`. **More than one screen, a whole site, or a redesign: `references/system.md` first.**

## 4. Make the picture first, then set type to it

A design lives on its picture. Before any layout code, make the one image, at full size, until it would hold the sheet alone → `references/pictures.md` (photo treatments, studio renders of real-looking objects, cut-outs, free sources).

Flat shapes made of plain SVG circles and rectangles read as clip art. Give the subject light, material and texture, or choose a look whose flatness is the point (cut paper, woodblock, stencil, sign painting) and carry its marks through.

Then the title, which must read at a glance: a title made of material, light or distortion is worth it only if every letter survives at thumbnail size. Then the facts, then the small print, aligned to an edge the title already uses.

## 5. Press check

```
PC proof design.html --size 1080x1350        add --full for a page; run again at 390x844, and pages at 1280x720
PC walk  site.html --size 1440x900           a whole site or set of screens, side by side
PC film  site.html --size 1440x900           motion as a strip of stills
```

Fix what it lists. The pictures land in `./presscheck/` (`--out` puts them elsewhere), with four close-ups (`-q1` to `-q4`). **Open the design, the proof sheet and every close-up**, for each size you deliver, and write one line per question about what you see in the picture:

1. **Two seconds.** What did you see first? Is it the First thing from step 1?
2. **Thumbnail and blur.** One clear shape, or several of equal weight?
3. **Size.** Could the biggest thing be a third bigger, or cropped harder? Try it once and compare.
4. **Touch.** Where do type and picture meet? If nowhere, it is a layout of boxes.
5. **Light.** Where does the light come from, and do all parts agree? Is there a true dark and a true light?
6. **Colour.** Where is the loud colour? Name every other place it appears and remove all but one. (Whole sites and apps: `system.md` says where it may return.)
7. **Close-ups.** Follow the outline of every object and every letter. A gap, black wedge, broken patch, jagged edge, part poking through, or letters that merge is a render fault: repair it in the picture before anything else. Then cut letters, text over busy picture, uneven margins.
8. **Aloud.** Read the title aloud from the picture. Does a covered or touching letter turn into another one?
9. **Facts.** Could you act on this from two metres, or with one thumb? Say when, where and what to do without searching.
10. **Take away.** Which element would nobody miss? Remove it.
11. **Swap test.** Put another company's name on it. If it still fits, it is not finished: go back to the World list.
12. **Default test.** Which parts did you not decide? → `references/defaults.md`

Fix the worst answer first, render, look again. Two rounds is the least; stop when a round changes nothing you can see. If three rounds do not lift it, the idea or the picture is weak: return to step 2, do not decorate.

## 6. Hand over

Give the file, the sentence from step 2, and anything the person must know: fonts loaded from elsewhere, picture credits, example data. If something still bothers you, say so.
