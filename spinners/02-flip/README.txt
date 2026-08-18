FLIP - GENLAYER LOADING SPINNER
================================

The mark as a struck token, flipping on its vertical axis while it bounces. The mark is mirror-symmetric, so half a turn reads as a whole one -- double the revolution for half the motion, and it lands face-on every time.

FILES
-----
  flip.html            open in a browser; follows the viewer's light/dark setting
  flip-on-light.html   locked to Ceramic Node #F5F5F5
  flip-on-dark.html    locked to Carbon Void #070707
  flip.svg             the animation alone, for inline use or <img>
  flip-on-light.svg    locked colour, for <img> on a light surface
  flip-on-dark.svg     locked colour, for <img> on a dark surface

USE
---
1. Open the .html directly, or copy its <style> block and the .gl-spinner
   element into your own page.
2. Or drop in the SVG:
   <img src="flip.svg" width="64" height="64" alt="Loading">
3. Inlined, the spinner takes its colour from CSS `color`, so one file covers
   both surfaces. Through <img> the colour has to be baked in, which is what
   the -on-light and -on-dark files are for.

SIZE AND SPEED
--------------
On the .gl-spinner element, replace size-64 with size-20, size-24, size-32,
size-48, size-64, size-96 or size-148, and speed-normal with speed-slow or
speed-fast. Or set --cycle directly. One cycle is 1.1s at normal speed.

SURFACE
-------
Put surface-light or surface-dark on the body or any ancestor.

ACCESSIBILITY
-------------
role="status", an accessible label, visually hidden "Loading" text, the
decorative SVG hidden from assistive technology, and a reduced-motion fallback
that keeps the mark breathing rather than freezing it -- a spinner still has to
say "alive".

NO DEPENDENCIES
---------------
No JavaScript, no webfont, no network request, no build step; CSS keyframes
only. Every class, keyframe and id is prefixed "flip-", so several of these
spinners can be inlined into one document without colliding.

NOTE
----
The tapered sliver at the crossover is deliberate: a flat mark at 90 degrees has zero width and would blink out twice a second without it. This one translates vertically, so it belongs on a page rather than inside a button.
