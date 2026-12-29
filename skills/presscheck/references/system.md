# More than one screen

For a whole website, an app flow, a redesign, a set of anything. One strong screen is a poster; a piece is strong when the fifth screen still has a reason to be looked at and could only belong to the first.

## 1. The thread

Choose one thing from the World list that can **do a different job on every screen**, and changes with the facts there. In an app for lending tools, a tape measure could give the distance to a neighbour, then the size of the tool, then the days you keep it, and run into red when you are late. A thread that only decorates each screen is a logo.

Before building, fill one line per screen or section:

| Screen | Visitor's question | Fact that answers it | What the thread does here | Shape of the layout | Loudness 1–5 |
|---|---|---|---|---|---|

- No two neighbours share a shape. If a row has nothing in the thread column, the thread is still a decoration, or the screen is not needed.
- Exactly one 5, at the moment that matters most: the first screen of a site, the confirmed or the alarming screen of an app. At most two 4s. The rest are quiet, so that these can be loud.
- **Pay off the clue.** What the first screen makes people notice (the worn patch, the empty hook, the red mark) must come back at the point where the text explains it, and show the answer there. A clue that never returns was decoration.
- The last screen answers the first: the thing finished, arrived, returned, at rest.

## 2. The rule sheet

Write these once as CSS variables, in one file or block that every screen uses, and never set a value outside it:

- **Type:** at most seven sizes below 40 px, plus one or two display sizes. One family with two or three weights, a second only for display.
- **Colour:** ground, second ground, ink, quiet ink, the loud one, one trouble colour. What each *means*, in a word. Over a whole piece the loud one may appear in three jobs that share that meaning: the clue, the main button, one full field of it at the loudest moment.
- **Space:** one side margin, one column grid, a scale such as 8 12 20 32 56 96 160.
- **Parts:** one filled button, one quiet one, one text link; one corner size and its inner one; one row; one field; one line weight.
- **Pictures:** one camera height, one light direction, one shadow, one finish, one level of realism. A lit, textured object beside a flat drawing is the most common break in a long page: draw both the same way or drop one. Objects seen from straight above on one surface are the easiest set to keep together; render object and shadow separately, so labels can sit between them.
- **Words:** the same name for the same thing, one voice, buttons that repeat the noun.
- **Data:** fix today's date, the people, prices, distances once, and check that every screen agrees, badges and counts included. A thing also looks the same everywhere, down to its markings: a tablet with a 10 on it has that 10 on every screen.

## 3. Order of work

1. The loudest screen, until it would stand alone. Plan where else its object appears: the middle of a page must not be type only between two strong ends.
2. The plainest one: a list, a price table, a form. This is where systems break. It must look like the same hand with no picture to help.
3. Take from those two what the rule sheet got wrong, then build the rest.
4. States: pressed, chosen, late, empty, error, sent. For a form, design the sent and the wrong state as carefully as the fields. Look at them with `--fill '#name=Ana'` and `--click`, and `shot --at '#form'` when they lie further down.

**One object through several sections** (a paper strip, a rope, a road): keep its width and its left edge in two CSS variables on the page, give every section its own piece cut from the same picture, and let its shadow fall sideways only, so the joins do not show.

Make three or four pictures well rather than one per section. Reuse one by cropping, turning, or showing it later in its life. Leave human figures out: rendered or drawn, they come out as mannequins. Show what people wear, hold and leave behind.

## 4. An existing site or app

1. `PC walk` it as it is, and note what must survive: words, links, names, order, functions, brand. Keep a copy.
2. Name what makes it generic, at most five things, in plain words. The usual ones: every section centred, rows of equal cards, icons that say nothing, everything the same size, a gradient instead of a picture.
3. Find the most particular sentence in the existing text. The idea is usually hidden there, in a line nobody designed for.
4. Work in this order: hierarchy, then layout, then type and colour, then the picture. If only a light touch was asked for, stop after type and colour.
5. Words inside a picture of the product (an invoice, a screen, a receipt) are part of the picture. Fill them from the page's own example; grey bars instead of words look unfinished. Everything else keeps the client's words.
6. At the end, compare text, links and ids with the copy, by script.

## 5. Look at the whole

```
PC walk index.html --size 1440x900        every screen of a long page, side by side; again at 390x844
PC walk 1.html 2.html 3.html --size 390x844     the screens of an app
```

It counts type sizes, buttons, corners, and sections built alike. Open the overview, then every full-size screen, and answer:

1. Cover the first screen. Do the others still belong to this client and nobody else?
2. Which screen is weakest? Which two are most alike? Those are next.
3. Squint at the overview: is there a rhythm of loud and quiet, dark and light, full and empty, or one even grey?
4. Follow one thing (a price, a tool, a date) through all screens. Does it look, read and count the same?
5. Do all pictures come from one world, with one light?
6. Stop at every scroll position: is anything empty, cut in half with no reason, or waiting for an animation? A name, its picture and its price must fit on one screen together, so a section with three people or products stays under one screen high.
7. Is the thing the visitor came for never more than one screen away?

Then `PC proof --full` for contrast and overlaps, and step 5 of SKILL.md for the loudest screen.
