# Motion

Motion explains or rewards. If neither, leave it out. One moving idea per view, taken from the subject: water settles, a shutter closes, a needle swings.

| Case | Values |
|---|---|
| Enter, leave | `cubic-bezier(.2,.8,.2,1)`, 180–280 ms; leaving about 20% shorter; from opacity 0 and `scale(.97)` or 8 px, never from 0 |
| Move on screen | `cubic-bezier(.65,.05,.36,1)`, 250–400 ms, on an arc if far |
| Menu, popover | from `scale(.95)` with the origin at its button, 150–180 ms |
| Press | `scale(.97)`, 120 ms |
| Hover | at most `scale(1.02)`, 150 ms, on the child of the hovered box |
| Tooltip | delay the first one 500 ms, the next ones not at all |
| Group | 30–60 ms apart, only if the container itself stands still |
| Drag, flick | spring that keeps the finger's speed, no bounce |
| Error | short sideways shake, last swing smallest, 350 ms |

- Animate `transform`, `opacity`, `clip-path`, `filter`. Nothing on key presses or things used all day.
- Overshoot and particles only for rare good moments.
- Opening sequence: picture first, then title, then the rest; under 1.2 s, and the page is usable from the start.
- Scroll scenes: the scroll position is the time axis, so it also plays backwards; keep a still version.
- The still must stand alone. Check it with `PC proof`, which waits `--wait` seconds, and honour `prefers-reduced-motion`.
- Ask for effects by what they should make people feel or understand, then build one well: a cursor lens that shows the inside, an exploded view tied to scroll, letters with variable weight near the pointer, a picture that settles from dots, a page that relights with the time of day.
