# GenLayer Portal spinners

Four loading spinners built from the GenLayer mark, for the
[Design the GenLayer Spinner](https://portal.genlayer.foundation/mission/12) mission.

**[See all four running &rarr;](https://jwattjr.github.io/genlayer-spinner-ideas/)**

Each is a self-contained folder. Open its `.html` in a browser and it runs: no
build step, no JavaScript, no webfont, no network request. CSS keyframes only.

| | Spinner | Idea | Built for |
| --- | --- | --- | --- |
| `01` | **[Fill](spinners/01-fill/fill.html)** | The mark as a vessel. One waterline crosses all three shapes at once. | Page and route loads |
| `02` | **[Flip](spinners/02-flip/flip.html)** | The mark as a struck token, flipping on its vertical axis while it bounces. | Page loads |
| `03` | **[Ring](spinners/03-ring/ring.html)** | A 24-tick charge meter with the mark held inside. | Buttons, cards, 20px |
| `04` | **[Register](spinners/04-register/register.html)** | Two halves drift out of alignment, then snap into register. | Inline, small sizes |

## The idea behind them

The GenLayer mark is three polygons: two mirrored blades meeting at an apex, and
a small kite underneath. That is already a picture of what the network does --
two independent halves converging on one core -- and a spinner is the only place
in a product where that can actually move.

So none of these rotate the logo. Each one runs the logo's own logic on a loop,
and each resolves into a correctly formed mark once per cycle rather than
dissolving into continuous motion. Borrowed from how games handle loading
screens: never a constant angular velocity, a beat you can count, anticipation
before a move, overshoot on arrival, and a payoff every loop so the hundredth
viewing is not dead air.

## Using one

Any folder can be taken on its own. Each ships the animation as a complete HTML
page and as a bare SVG, in three colour treatments:

- `NAME.html` -- follows the viewer's light/dark setting
- `NAME-on-light.html` / `NAME-on-dark.html` -- locked surface
- `NAME.svg` -- inline it, or use it as `<img>` or a CSS background
- `NAME-on-light.svg` / `NAME-on-dark.svg` -- locked colour, for `<img>`

Inlined, the spinner inherits CSS `color`, so one file covers both surfaces.
Through `<img>` the colour has to be baked in, which is what the locked variants
are for: inside an `<img>`, `prefers-color-scheme` follows the operating system
rather than the page the image sits on.

Swap `size-48` for `size-20`, `size-24`, `size-32`, `size-64`, `size-96` or
`size-148`, and `speed-normal` for `speed-slow` or `speed-fast`. Or set
`--cycle` directly.

## Colour

Carbon Void `#070707` and Ceramic Node `#F5F5F5`, and nothing else.

Monochrome is a choice, not an omission. The brand guidance asks for a "stark,
high-contrast primary core, stripped of all visual noise", and a loading state
seen hundreds of times a day is where that argument is strongest -- it has to
survive being looked at more often than anything else in the product. Because
every spinner inherits `color`, dropping Kinetic Cobalt `#110FFF` or the
Portal's orange back in is a one-line change at the point of use.

## Accessibility

`role="status"` with an accessible label, visually hidden "Loading" text, and
the decorative SVG hidden from assistive technology. Under
`prefers-reduced-motion` the mark stops moving but keeps breathing -- a spinner
still has to say "alive", so it fades rather than freezing.

## Repository

```
index.html            all four, six sizes, both surfaces
spinners/             one self-contained folder per spinner
portal-harness.html   the spinners inside a mock Portal page
build_*.py            sources; everything above is generated
```

`portal-harness.html` is a test bench, not a deliverable. The Portal's loading
states are small -- stat cards at 28px, panels at 40, buttons at 18 -- and a
spinner reads very differently there than it does at 148px on a blank swatch.
It is a local mock, not affiliated with or served by GenLayer.

### Rebuilding

```bash
python build_svgs.py        # the four master SVGs
python build_submission.py  # wrap them into standalone bundles
python build_gallery.py     # index.html + spinners/README.md
python build_harness.py     # the mock Portal test bench
python check.py             # verify the committed output is current
```

`build_submission.py` refuses to write a file containing a script tag, an
external stylesheet, a remote URL, a CSS import or a JavaScript timer, or one
missing its status role, fallback text or reduced-motion rule. `check.py`
re-runs the generators and fails if anything committed has drifted from source.

Switzer, used by the test bench only, is licensed free from
[Fontshare](https://www.fontshare.com/fonts/switzer). The spinners themselves
use no fonts.
