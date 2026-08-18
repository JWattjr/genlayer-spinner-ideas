FILL - GENLAYER LOADING SPINNER
================================

The mark as a vessel. One waterline crosses all three shapes at once, which is what makes three disconnected polygons read as a single container. The core stays empty for the whole climb and locks solid at the top, and the lock is what releases the pour.

FILES
-----
  fill.html            open in a browser; follows the viewer's light/dark setting
  fill-on-light.html   locked to Ceramic Node #F5F5F5
  fill-on-dark.html    locked to Carbon Void #070707
  fill.svg             the animation alone, for inline use or <img>
  fill-on-light.svg    locked colour, for <img> on a light surface
  fill-on-dark.svg     locked colour, for <img> on a dark surface

USE
---
1. Open the .html directly, or copy its <style> block and the .gl-spinner
   element into your own page.
2. Or drop in the SVG:
   <img src="fill.svg" width="96" height="96" alt="Loading">
3. Inlined, the spinner takes its colour from CSS `color`, so one file covers
   both surfaces. Through <img> the colour has to be baked in, which is what
   the -on-light and -on-dark files are for.

SIZE AND SPEED
--------------
On the .gl-spinner element, replace size-96 with size-20, size-24, size-32,
size-48, size-64, size-96 or size-148, and speed-normal with speed-slow or
speed-fast. Or set --cycle directly. One cycle is 2.8s at normal speed.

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
only. Every class, keyframe and id is prefixed "fill-", so several of these
spinners can be inlined into one document without colliding.

NOTE
----
Built for page and route loads. The waterline needs room: the small-size lift keeps the mark legible down to 24px, but the level itself stops reading below about 40px, so pair it with Register or Ring for buttons and inline states.
