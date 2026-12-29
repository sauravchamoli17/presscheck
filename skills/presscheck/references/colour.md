# Colour

## Build it in this order

1. **Ground** (about 60%). Pale, dark or a full strong colour. Pure white and pure black only on purpose.
2. **Ink** (about 30%). The other end of the scale, leaning in hue: deep wine, bottle green, umber, navy, or bone, mist, straw. Contrast at least 7:1 with the ground, so type is never a problem.
3. **Loud** (10% or far less). One colour that neither of the others contains, on the subject itself: the paint, the water, the lit window. One echo at most: a headline word or the main button.

**Choosing the loud one**
- Look in the subject first: a real material or light that is already there.
- Else go across the wheel from the ground: blue and orange, pink and green, yellow and violet.
- Light on a dark ground, deep on a pale ground. Warm on a cool sheet, cool on a warm one.
- It must be the most saturated thing on the sheet. If two colours fight, calm the big field and leave the hero.
- If the ground is itself loud (a full red sheet), the loud slot goes to black, white or the complement, and the rest stays in the ground's family.

**The obvious colour is a warning.** Sea is not always blue, sun not always orange, eco not always green, tech not always dark, medicine not always white. Ask what colour the subject has at another hour, in its packaging, tools, inside, or on old printed matter about it.

## Get the numbers right (OKLCH)

- One ramp, one hue: hold `h`, step `l` evenly, raise `c` a little towards the middle. Two blues with different hues look like a mistake.
- Greys carry the ground's hue at `c` .005–.02.
- Mix gradients in `oklch` or `oklab` (`linear-gradient(in oklab, …)`), never grey in the middle.
- Text on a coloured panel is a very dark or very light step of that colour, not black or grey.
- Shadows on colour: same hue, darker. Success and error are re-shaded to sit with the palette, and always also said in words.
- Dark screens: back L .15, card .20, menu .26. Nearer is lighter. Lower the chroma of everything by about a quarter.

## Gradients

Three stops: a dark anchor, a saturated middle, a pale exit, unevenly spaced, one colour owning more than half. Always grain on top, or it bands. The richest ones come from a blurred shape put through a colour map (`PC treat - out.png "canvas …; form …; blur …; map …; grain …"`), not from CSS.

Text over a photo: darken only behind the text, with an eased fade of 6 or more stops, for example alpha .78, .74, .62, .45, .27, .12, .03, 0. A two-stop fade leaves a visible line.

## Starting points

Use them to see how far palettes can move, then make your own from the subject.

| Ground | Ink | Loud | Feels like |
|---|---|---|---|
| `#C9D3CF` wet slate | `#17211F` | `#E4502B` buoy | cold morning, one flag |
| `#E9B7A8` plaster | `#3B0F14` | `#1F8A5B` leaf | courtyard |
| `#101418` | `#DCE3E6` | `#F2A93B` lamp | night work |
| `#5E1224` wine | `#F3E3D6` | `#8FD3E8` ice | theatre, cold drink |
| `#D8D34A` acid straw | `#1B1D12` | `#6A3FC2` violet | loud market |
| `#1F3B2C` cutting mat | `#EFE9D6` | `#F0532D` | workshop |
| `#B9C7E6` haze | `#111B3A` | `#F25F4C` coral | high altitude |
| `#D9D2C5` raw board | `#1C1B1A` | `#1C1B1A` (black alone) | confidence |
| `#E2401B` full red | `#1A0B08` | `#F6EFE6` white | alarm, sport |
| `#7E8F6A` lichen | `#12180F` | `#F4C9D6` petal | field guide |
