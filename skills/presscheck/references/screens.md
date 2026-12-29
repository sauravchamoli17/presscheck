# App screens and components

## The screen

1. What does the person need in the next five seconds? That value or action takes a third to half of the screen, in the largest type. Everything done or later is small.
2. **The interface is the picture.** Sharp shapes, exact spacing and confident type do the work here. Borrow one physical thing from the subject only if it carries state or is the control, and draw it as crisply as the buttons. A photo-like render inside a tool looks pasted in, unless it is the control or the state itself and appears on every screen; otherwise keep it for onboarding, empty states, and the things people browse: sold, lent, rented, listed. Those deserve real pictures, all from one camera and one light.
   Best of all, let one drawn object do three jobs: it is the button, it shows the state (full, pressed, empty), and repeated small it counts what is left, by day or by step. Then a number like "3 rides left" explains itself.
   But the familiar version of the job must survive: both ends of a range can be changed, the next month can be reached, a place has a way there, and the page about a thing shows all of it once. If someone misses the idea completely, the screen still works like any good app; a hint in small grey text is not a control. Look at each screen's usual parts (map, calendar, times, contact, price) and leave one out only on purpose.
3. Colour marks **now**. Past and future are quiet, but trouble is not: late, cancelled, low and overdue each get a word and a colour. In a blurred screenshot only the main action should remain. If every screen has its own strong ground, the ground carries the meaning and the main button stays dark on all of them.
4. Lists: the content is the surface. Try no cards, only spacing and one alignment line, before adding boxes.
5. States are part of the design: done, late, empty, loading, error, offline. Say what happened and offer the next step. Asked for a fixed number of screens, make those and name the missing states when you hand over.
6. Safety: undo instead of "are you sure", nothing important by colour alone, delete away from save. Health, money and travel screens: names and amounts never cut off, never grey on grey.

**Drawn objects** (SVG): one light for the whole app, from the top left. Each piece gets a two- or three-stop gradient from its light side to its dark side, a soft offset shadow in the ground's dark colour at 25%, a thin darker edge, and one highlight: a stroke along the light side, not a white blob. Metal and foil: five stops, light and dark in turn, at one angle. Make one function per object with a size and a state, and look at it both large and at its smallest.

**Older or tired eyes, sun, gloves:** nothing under 18 px, body 20–22, main button 64–76 px high, other targets 56, text 7:1, every sign next to a word, one task per screen.

Say where the person is: app or section name and date, small, at the top. A drawing of data must be recognisable as the thing (a table seen from above has chairs), not only as a grid. Compose the full height: status bar, content, action, and something deliberate at the bottom. An empty third means the main thing should grow. Anything with times runs in time order, past above, now in the middle and largest, later below; done items carry a mark, not only a paler colour. Every row has the same anatomy.

Canvas: 390×844, status bar drawn (time left, signal, wifi and battery right, 17 px semibold, in the ink colour), no phone around it, with 59 px status area on top and 34 px at the bottom. Nothing but the page's own background runs under the bottom 34 px. Main action within thumb reach, directly under the thing it acts on. A tab bar when the app plainly has other sections. Use the platform's own patterns for navigation.

## Details that show

- **Corners:** inner radius = outer radius − border − padding; not below half the outer one.
- **Alignment:** draw every left edge as a line. Aim for three or fewer.
- **Optical centring:** play and download icons move 1–2 px towards their light side; a trailing arrow gets 2–4 px less padding.
- **Icons:** one set, stroke as thick as the text stems next to it, 20–24 px, filled only when active.
- **Buttons:** text about half the height, sides at least twice the top padding, a verb and what exactly it acts on ("Pay £48", "Book the 9:30").
- **Hit areas:** 44 px, and neighbours touch so there is no dead gap.
- **Numbers:** tabular, right-aligned in columns; unit smaller, on the same baseline.
- **Fields:** label above, 16 px text, right `inputmode` and `autocomplete`, error on leaving the field.
- **Long names** are cut in the middle if the end tells them apart.
- **Edges:** borders as ink at 10–14% alpha, so they work on any ground. Shadows: two or three small tinted ones, or none.
- **Dark:** nearer is lighter. No pure white text in long passages.
- **Focus ring** 2 px with a 2 px gap, always there for keyboards.
- **Hover** only inside `@media (hover: hover)`; the active row's highlight reaches past the text column so text does not shift.

## App store screenshots

One panorama across all frames, in the brand's own colours and shapes. One headline of 2–5 words per frame, readable at 100 px width. First three frames: promise, proof (only true awards and ratings), best feature. Phones bleed off the bottom or are dropped in favour of an enlarged piece of the screen. Something crosses every gap.
