# Type

## Choose a voice

Say how the subject would speak in three adjectives, then pick a face you can defend with one of them. All of these are on Google Fonts (checked December 2026). Self-host for production.

| Voice | Faces |
|---|---|
| Loud, narrow | Anton, League Gothic, Big Shoulders Display (100–900), Sofia Sans Extra Condensed (1–1000), Saira Extra Condensed |
| Loud, wide | Archivo `wdth 125` 800, Anybody `wdth 150` 900, Unbounded, Krona One, Dela Gothic One, Boldonse |
| Easy to read for weak eyes | Atkinson Hyperlegible Next |
| Calm, exact | Hanken Grotesk, Schibsted Grotesk, Host Grotesk, Familjen Grotesk, Onest, Archivo 400–500 |
| Sharp, elegant | Bodoni Moda, Playfair (variable, `opsz`), Imbue, Italiana, Rozha One |
| Bookish | Newsreader, EB Garamond, Libre Caslon Condensed, Libre Caslon Display, Young Serif, Gloock |
| Sturdy, trade | Besley, Hepta Slab, Alfa Slab One, Bowlby One, Ultra |
| Playful | Bagel Fat One, Shrikhand, Chango, Climate Crisis, Rubik 900, Tilt Warp |
| Machine | Martian Mono, DM Mono, IBM Plex Mono, Courier Prime, Special Elite, Doto, Sixtyfour, Pixelify Sans |
| Period | Limelight, Poiret One, Monoton, Jacquard 24, Manufacturing Consent |
| Hand | Reenie Beanie, Nothing You Could Do, Homemade Apple, Pinyon Script |

Faces that arrive unasked: Inter, Roboto, Space Grotesk, Instrument Serif, Playfair Display, Fraunces, Geist, JetBrains Mono, DM Serif Display. Use one only with a reason you can say.

One display face and one text face, or one variable family at two extremes. A third voice only for real data (mono) or one handwritten line.

## Sizes

- **Sheets:** title fills 80–100% of the width or height; date, place and price 3.2–5% of the short side (35–54 px on 1080), heavier than the rest; credits and small print 1.8–2.4%. Three sizes are enough.
- **Pages:** first-screen headline `clamp()` up to 9–16vw for a word or two, 5–7vw for a sentence. Body 17–19 px. Labels 13–14.
- **Screens:** 16 body, up ×1.5, down ÷1.2; the one value that matters 56–120 px.
- Fit a word to its measure by script (measure at 100 px, scale), not by guess. Use width axes instead of `transform: scaleX`.

## Set it properly

- Leading: display .82–.95, headings 1.05–1.15, body 1.5–1.6. A comma, g or y must not touch the line below: read every line pair at full size, and open the leading or change the break. Tracking: display −.02 to −.045em, heavy faces half of that, prices and other figures 0 to −.01em (£, 2, 4 and 0 run into each other first), small caps labels +.04 to +.08em, body 0.
- Big type has side bearings: pull the first letter left (about −.05em) until its stem aligns with the small text below.
- `text-wrap: balance` for headings, `pretty` for paragraphs. No single word on the last line. Lines of 45–75 characters.
- Real quotes and apostrophes (“ ” ’), also in a client's own text, `font-variant-numeric: tabular-nums` in tables and timers, hang the opening quote.
- Sentence case for reading, caps for short display. No bold body, nothing under weight 400 below 20 px.
- Kern display pairs by eye at full size: `AV`, `LT`, `To`, `11`.
- Vary letters inside a word only if the change says something (a word that melts, stretches, floods). Draw it or use a variable axis per letter.
- Wait for `document.fonts.ready` before any script measures text.

## Type as the picture

When there is no picture, a word can be one: cropped by three edges, filled with a treated photo (`background-clip: text`), built from the subject's material, cut by an object passing through, repeated until it becomes a field, or set at 400 px with one letter replaced by the thing itself.
