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
- The opening state belongs in the CSS, not in a script that runs later: otherwise the finished picture flashes, jumps back and then plays. `PC film` at 0 and 80 ms shows it.
- The still must stand alone, and `prefers-reduced-motion` gets that still at once.
- See motion before you call it done: `PC film PAGE --size 1440x900` shows eight moments after loading, `--click '#menu'` what a click sets off, `--scroll 900-2700` a scroll scene. Every frame should look composed; a blank or half-built one is a fault visitors see.

## Effects that show something

An effect earns its place when it lets people see a thing they could not see in a still. Build the still first, name its one weakness, then choose. One per page, on the picture, never on text people must read.

| The subject has | Effect | In `effects/effects.js` |
|---|---|---|
| an inside, a hidden layer, a before | a round window under the pointer | `lens` |
| two states: sketch and house, day and night | a line to drag between them | `compare` |
| parts, steps, a turn, a day passing | the scroll takes it apart or moves the clock | `scene` |
| a printed or photographic past | the picture settles out of dots, once | `settle` |
| water, cloth, heat, glass | rings run through the picture and calm down | `liquid` |
| depth: a view, a room, a stage | layers slide against each other | `depth` |
| a name that should feel alive | letters gain weight near the pointer | `weight` |
| one sentence that carries the page | its words darken as you scroll | `read` |
| four to seven equal places or people | tall strips, the chosen one opens | `STRIPS` (CSS) |
| a few chapters in order | sheets that land on each other | `STACK` (CSS) |

Open the file, copy the one function and the CSS in its comment, and set it to the subject. All work with touch, keyboard and less motion. `settle` and `liquid` read the picture's pixels, so embed it or serve the page over http; opened straight from disk they simply stay still.
