# GenLayer Portal spinners

Four loading spinners built on the GenLayer mark. Each one is a **self-contained
folder** -- open its `.html` in a browser and it runs. No build step, no
JavaScript, no webfont, no network request; CSS keyframes only.

Open [`index.html`](../index.html) at the repo root to see all four at six sizes
on both surfaces.

| | Spinner | Standalone | Idea | Best at |
| --- | --- | --- | --- | --- |
| `01` | **Fill** | [`01-fill/fill.html`](01-fill/fill.html) | The mark as a vessel. | Page and route loads |
| `02` | **Flip** | [`02-flip/flip.html`](02-flip/flip.html) | The mark as a struck token, flipping on its vertical axis while it bounces. | Page loads |
| `03` | **Ring** | [`03-ring/ring.html`](03-ring/ring.html) | A 24-tick charge meter with the mark held inside. | Buttons, cards, 20px |
| `04` | **Register** | [`04-register/register.html`](04-register/register.html) | Two halves drift out of alignment and wander, quietly disagreeing, then snap into register and the core lands. | Inline, small sizes |

## Using one

Any folder can be taken on its own. Inside each, the animation ships as a
complete HTML page and as a bare SVG, in three colour treatments:

- `NAME.html` -- follows the viewer's light/dark setting
- `NAME-on-light.html` / `NAME-on-dark.html` -- locked surface
- `NAME.svg` -- inline it, or use it as `<img>` or a CSS background
- `NAME-on-light.svg` / `NAME-on-dark.svg` -- locked colour, for `<img>`

Inlined, the spinner inherits CSS `color`, so one file covers both surfaces.
Through `<img>` the colour has to be baked in, which is what the locked variants
are for: inside an `<img>`, `prefers-color-scheme` follows the operating system
rather than the page the image sits on.

## Size, speed, surface

On the `.gl-spinner` element swap `size-48` for `size-20`, `size-24`, `size-32`,
`size-64`, `size-96` or `size-148`, and `speed-normal` for `speed-slow` or
`speed-fast`. Or set `--cycle` directly. Put `surface-light` or `surface-dark`
on any ancestor.

## Accessibility

Every file exposes `role="status"` with an accessible label, visually hidden
"Loading" text, and hides the decorative SVG from assistive technology. Under
`prefers-reduced-motion` the mark stops moving but keeps breathing -- a spinner
still has to say "alive".

## Colour

Carbon Void `#070707` and Ceramic Node `#F5F5F5`, and nothing else. The
animations are monochrome by choice: the brand guidance asks for a "stark,
high-contrast primary core, stripped of all visual noise", and a loading state
seen hundreds of times a day is where that argument is strongest. Because each
spinner inherits `color`, putting Kinetic Cobalt `#110FFF` back in is a one-line
change at the point of use.

## Rebuilding

```bash
python build_svgs.py        # the four master SVGs
python build_submission.py  # wrap them into standalone bundles
python build_gallery.py     # root index.html + this file
```

`build_submission.py` refuses to write a file that contains a script tag, an
external stylesheet, a remote URL, a CSS import or a JavaScript timer, or that
is missing its status role, fallback text or reduced-motion rule.
