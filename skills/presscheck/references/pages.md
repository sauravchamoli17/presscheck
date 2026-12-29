# Websites

More than a first screen? Fill the table in `system.md` before anything here.

Familiar skeleton, unfamiliar picture. People should find name, promise, price and button without thinking; the surprise is in what they see.

## First screen

- One picture or live object that shows the product's world, 60–100% of the screen, running behind or through the headline and off at least one edge.
- A stranger can say what it is, for whom, when and what to press, from the first screen alone, on both sizes.
- The headline keeps every letter, on the phone too: let the object cover the space between words or a letter's middle, never an ending, and never a price or a date. A name that is part of a picture gets its own phone picture, so it stays whole.
- Headline: the promise in the reader's words, up to 7 words, or the name alone if the name is the picture. One line of support. **One** filled button, 52–64 px high; a second action is outlined or a link. Three links at most, unless the page already has more that must stay.
- Best first screens *do* the product: the reading, the map, the sound, the sheet, with believable example data that is labelled as an example.
- The next section shows at the bottom edge by 40–80 px, or the picture runs on into it (not when the job is one screen only).
- Look once at 1280×720 too: pictures and threads that were clear of the button at 900 px high often are not.
- Use `100svh` minus nothing hidden, with a `min-height`, and check 1440×900 and 390×844; layouts tied to `vw` or `svh` also at 820×1180 and 2560×1200.

## Below it

Give every section its own shape. In five sections use at least four of these: full-bleed picture with one sentence · oversized demonstration of one feature · long left column with a sticky picture · one giant number or price · a table that is a pleasure to read · a strip that runs off the side · a quiet text-only paragraph at 32–40 px. No two neighbours alike, no row of three equal cards.

- **How it works:** show the real screen, sheet or object at each step, large, not icons.
- **Pricing:** price is display type. Two plans side by side as two unequal shapes; difference in one line each.
- **Forms:** the last screen people see, so design it as one: a sentence to complete, a sheet, a ticket; what they chose earlier is already filled in; the sent state says what happens next and when. No inbox or endpoint given: keep the form working up to that point, say plainly that nothing was sent and give the other way (ring, visit, copy the text). List missing contact details in your hand-over; do not invent them.
- **Rhythm:** ground colour changes once or twice on the page, at a moment that means something (morning to night, outside to inside).
- **Spacing:** 120–200 px between sections, 24–40 px inside. More above a heading than below it. A stretch of more than a third of a screen with nothing in it is a gap, however good its gradient.
- **Type that must sit exactly on a picture** (on its tiles, lines, boards): make one unit of the picture a CSS length, `--u: min(2.4vw, 4svh)`, and give the picture, the type and the distances in that unit.
- **Lists as pictures** (weeks as boards, days as steps): each piece carries something to read, or the row gets shorter.
- **Footer:** the last picture. Links on flat colour that melts into one wide image whose sky is the page colour, or the name at full width, cut by the edge.

## Phone

Redesign, do not shrink: crop the picture tall, headline 13–18vw for a word and 9–11vw for a sentence, button full width within thumb reach, no sideways scroll, and one idea per screen height.

## Real page, not a picture of one

Semantic HTML, alt text, visible focus, 44 px targets, `prefers-reduced-motion`, pictures with width and height, text that is text. Every link and button does something or says it is a sample.
