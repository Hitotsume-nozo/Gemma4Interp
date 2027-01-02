# DIRECTIVE — gemma4interp-page
COMPLETENESS RULE: Zero blank slots. Every value explicitly specified.
NUMERIC DENSITY RULE: Floor >= 12 numeric tokens per scene (deg|vh|%|s|stiffness|damping|lerp).

## 0 ROUTING / ANCESTORS / LOAD LIST
- concept: **Archival Interpretability Monograph** (Concept Alpha selected over dark-terminal Concept Beta because matplotlib plates rendered on light paper integrate onto bone `#F5F1E8` via `mix-blend-mode: multiply` like engraved laboratory folios; no prior `usage.log` entries exist so archetype diversity gate passes). Thesis: A reader descends through Gemma 4 E2B's 35 decoder layers as an engraved scientific monograph—opening on the `<bos>` calibration threshold, unfolding the three observational/interventional methods, inspecting the four empirical plates, and dissecting the L13→L25 sliding-attention circuit and L3 PLE gatekeeper.
- routing per element:
  - Hero Threshold (Act I): STRICT (editorial serif + asymmetric plate preview)
  - Methodology Index (Act II): SYNTHESIS (numbered 01/02/03 protocol rows with collapsible math & code references)
  - Empirical Plates (Act III): STRICT (pinned asymmetric plate stage with clip-wipe transitions between clean/corrupt `<bos>` and single/aggregate patching plots)
  - 6-Part Circuit Dissection (Act IV): SYNTHESIS (asymmetric 12-col ledger + interactive L0–L34 circuit SVG tracing L3 PLE, L13 sliding writer, L14 full bank, L25 sliding reader)
  - Colophon & Repo Exit (Act V): MICRO (hairline index links to `Logitz.py`, `causal.py`, `residual_hook.py`, `loader.py`, `dum_e.md`, `LICENSE`)
- ancestors (2 loaded from `design-library`, distinct roles):
  - `awwwards-winner-18-com` → TOKEN & COMPOSITION → bone `#F5F1E8`, ink `#141210`, vermilion `#FF4500`, 12-col asymmetric grid (headline cols 1–9, imagery bleeding right), one-word italic display serif + grotesque body + mono technical labels
  - `awwwards-winner-41-com` → MOTION → line-mask reveals (`y 110% -> 0%`, `expo.out`, `1.1s`), `clip-wipe` image plates, `scroll-progress` rail binding, `text-scramble` micro-index labels, static grain overlay (`4%` opacity)
- SIGNATURE MOVE: **Fixed 35-Layer Vernier Rail (`L00–L34`) & Interactive Layer-Boundary Switch** — a vertical right-margin oscilloscope scale synchronized to document scroll progress (`lerp 0.12`) with clickable tick detents marking `L03` (PLE gatekeeper), `L12` (peak `+1.158`), `L13` (sliding KV writer), `L14|L15` (KV boundary), `L25` (sliding reader), and `L34` (identity trap), paired with an interactive clean/corrupted `<bos>` & plain/`+PLE` toggle right beside the empirical plates.
- SKILLS TO LOAD: `art-direction-editorial`, `gsap-core`, `gsap-performance`
- R&D FLAGS: Pure static GitHub Pages HTML/CSS/JS (zero build step, serves directly from repo root with `.nojekyll`). WebGL omitted intentionally (R3F ladder rung L3 → pure 2D Canvas/SVG + GSAP ScrollTrigger + Lenis for deterministic, zero-GPU-throttle rendering of scientific plates and math formulas).

## COORDINATE & LAYER TOPOLOGY
- Background canvas/grain layer: `z-0` | `pointer-events: none` (static 200x200 procedural noise data-URI tile, `opacity: 0.04`, `background-repeat: repeat`)
- Content layer: `z-10` | `pointer-events: auto` (all prose, tables, math formulas, plots, interactive toggles, `<main>` with `overflow-x: clip`)
- Ambient HUD / Marginalia / 35-Layer Vernier Rail: `z-20` | `pointer-events: none` on container, `pointer-events: auto` on nav links, rail ticks, audio toggle, and `<bos>`/`PLE` switches
- Progress hairline & Lightbox plate modal: `z-50` | `pointer-events: none` on progress bar, `pointer-events: auto` on open plate inspection modal

## SCENE 01 — Threshold / Overture (`#abstract`)
- act role: THRESHOLD
- pin spine: unpinned hero `100vh` | `pinSpacing: false` | `anticipatePin: 0`
- rest state: 12-col asymmetric grid; display title cols `1–9` (`translateY(110%)` inside `overflow: hidden` masks, `rotateZ(0deg)`), abstract blockquote cols `1–6` offset down `4vh`, telemetry strip cols `8–12` offset right `2%` (`rotateZ(-0.4deg)` on stamped experiment badge, `1px` hairline border at `12%` ink).
- entry: title lines `y: 110% -> 0%` with `expo.out`, `duration: 1.1s`, `stagger: 0.09s`; abstract `y: 28px -> 0px`, `opacity: 0 -> 1`, `power4.out`, `duration: 0.9s`, `delay: 0.25s`; metric strip `clipPath: inset(0 100% 0 0) -> inset(0 0% 0 0)`, `duration: 0.85s`, `delay: 0.35s`.
- scrub: parallax on hero decorative L0–L34 schematic SVG (`y: 0% -> 14%`, `opacity: 1 -> 0.35`, `ease: none`, `scrub: 1s`, range `0.0 -> 1.0`).
- hover/pointer: primary CTA & jump chips use magnetic spring pull (`lerp: 0.14`, max offset `10px`, `transform` only); micro index `text-scramble` duration `0.45s`.
- exit/handoff: bottom `1px` vermilion hairline expands `0% -> 100%` into Scene 02 at `scrub: 0.8s`; hero content drifts `y: -6vh`.
- type hierarchy: display `Fraunces` `clamp(3.2rem, 8.2vw, 8.6rem)` leading `0.92`, tracking `-0.025em`, italicizing exactly one word (`Inside`); body `Inter` `16px` leading `1.65`; micro `JetBrains Mono` `10px` uppercase tracking `0.25em` at `55%` opacity.
- palette role: background `#F5F1E8` (bone), ink `#141210` (carbon ink), accent `#FF4500` (vermilion).
- degrade `<768px`: single-column flow `min-height: 92vh`, `padding: 12vh 6vw 8vh`, badge `rotateZ(0deg)`, schematic scales to `100%` width below abstract, `overflow-x: clip`.
- reduced-motion: `progress: 1`, all transforms cleared (`translateY(0%)`, `opacity: 1`, `clipPath: inset(0 0% 0 0)`), scramble disabled.

## SCENE 02 — Exposition / Methodology Ledger (`#methodology`)
- act role: EXPOSITION
- pin spine: `min-height: 115vh` with sticky left index column (`position: sticky; top: 14vh`) | `pinSpacing: false` | `anticipatePin: 1`
- rest state: asymmetric 12-col split; sticky chapter ledger cols `1–4` (`rotateZ(0deg)`), scrollable protocol cards `01 Logit Lens`, `02 DLA`, `03 Causal Patching` cols `5–12` offset by `3vh` vertical rhythm and staggered hairline dividers (`1px` at `12%` ink). Initial reveal state: `y: 36px`, `opacity: 0`, `rotateZ(0.35deg)` alternating `-0.35deg` on protocol formula strips.
- entry: per-protocol block enters at `top 84%`, `y: 36px -> 0px`, `rotateZ: ±0.35deg -> 0deg`, `opacity: 0 -> 1`, `power4.out`, `duration: 0.85s`, `stagger: 0.08s`.
- scrub: sticky protocol indicator hairline tracks active method (`0.0 -> 0.33 -> 0.66 -> 1.0`, `ease: none`, `scrub: 0.6s`).
- hover/pointer: source-file links (`Logitz.py`, `residual_hook.py`, `causal.py`) invert background/ink (`0.22s`) with hairline arrow shift (`+6px`, `lerp: 0.18`).
- exit/handoff: marquee ticker divider (`18s` linear loop, `1px` top/bottom hairlines at `12%` ink) separates Act II from Act III plates.
- type hierarchy: section display `Fraunces` `clamp(2.4rem, 5.2vw, 5.0rem)` leading `0.95`, tracking `-0.02em`, one word italicized (`Protocol`); body `Inter` `15.5px` leading `1.7`; equations via KaTeX in `JetBrains Mono`-bordered archival strips (`14px`–`15px`).
- palette role: background `#F5F1E8`, ink `#141210`, accent `#FF4500`.
- degrade `<768px`: sticky column disables (`position: static`), collapses into stacked `100%` width ledger with `6vh` gaps, `rotateZ(0deg)`, formulas horizontally scrollable (`overflow-x: auto`).
- reduced-motion: `progress: 1`, all blocks static at `opacity: 1`, `translateY(0%)`, `rotateZ(0deg)`, marquee paused (`animation: none`).

## SCENE 03 — Climax / Empirical Plates (`#findings`)
- act role: CLIMAX
- pin spine: desktop `>= 768px` pinned plate header transition `120vh` for `<bos>` comparison + flowing full-width plate spread for causal patching (`pinSpacing: true`, `anticipatePin: 1`, scroll buffer `10vh` between interactive plate groups).
- rest state: asymmetric 12-col plate spread; narrative & top-5 logit tables cols `1–5` (`rotateZ(0deg)`), engraved plot plates (`./Plots/dla_logit_lens.png`, `./Plots/dla_logit_lens_corrupted.png`, `./Plots/phase3_patching_single.png`, `./Plots/phase3_patching_aggregate.png`) cols `6–12` bleeding `2vw` toward right viewport edge (`rotateZ(-0.25deg)` resting frame before alignment to `0deg`). Plates use `mix-blend-mode: multiply` inside `1px` hairline frames (`12%` ink).
- entry: plate images reveal via `clipPath: inset(0 0 100% 0) -> inset(0 0 0% 0)` and `scale: 1.12 -> 1.0`, `power4.out`, `duration: 0.95s`, `stagger: 0.1s`; top-5 table rows stagger `0.06s`, `x: -14px -> 0px`, `opacity: 0 -> 1`.
- scrub: active pinned comparison scrubs a clean-vs-corrupted `<bos>` clip wipe (`inset(0 100% 0 0) -> inset(0 0% 0 0)`), mapped `0.0 -> 1.0`, `ease: none`, `scrub: 0.9s`, with manual toggle override (`0%`, `50%`, `100%` snaps in `0.45s`).
- hover/pointer: clicking any plot opens the `z-50` archival lightbox modal (`scale: 0.96 -> 1.0`, `duration: 0.35s`, `expo.out`); hovering plot plates nudges caption vernier (`lerp: 0.1`, `rotateZ: 0deg`); interactive `With <bos>` / `No <bos>` and `Single Pair` / `14-Pair Aggregate` buttons spring-respond (`stiffness: 240`, `damping: 24`).
- exit/handoff: L3 Gatekeeper diagnostic strip wipes upward (`clipPath: inset(100% 0 0 0) -> inset(0% 0 0 0)`, `0.7s`, `power4.out`, trigger `top 82%`) handing directly into Act IV circuit dissection.
- type hierarchy: display `Fraunces` `clamp(2.5rem, 5.4vw, 5.2rem)` leading `0.94`, italicizing one word (`Empirical`); table data `JetBrains Mono` `12.5px` tabular numerals; micro plate indices (`PLATE 01 — 04`) `10px` uppercase tracking `0.25em` at `55%` opacity.
- palette role: background `#F5F1E8`, ink `#141210`, accent `#FF4500`.
- degrade `<768px`: `gsap.matchMedia()` kills ScrollTrigger pin and clears pin-spacers; clean and corrupted `<bos>` plots stack vertically at `100%` width with `4vh` spacing, interactive toggle remains live, tables scroll horizontally via `overflow-x: auto; -webkit-overflow-scrolling: touch; overscroll-behavior-x: contain`.
- reduced-motion: `progress: 1`, pins killed, all 4 plates visible simultaneously at `opacity: 1` and `scale: 1.0`, `clipPath: inset(0 0% 0% 0)`.

## SCENE 04 — Deceleration / 6-Part Circuit Dissection (`#discussion`)
- act role: DECELERATION
- pin spine: `min-height: 120vh`, unpinned reading pace with sticky SVG circuit diagram cols `1–5` (`position: sticky; top: 12vh`) | `pinSpacing: false` | `anticipatePin: 1`.
- rest state: asymmetric 12-col dissection; interactive 35-layer **L13→L25 Sliding Circuit & L3 PLE Gatekeeper SVG** cols `1–5` (`rotateZ(0deg)`), six numbered editorial entries (`01 Early Cliff` through `06 Top-Peak Trap`) cols `6–12` alternating horizontal indents (`0%` and `3%`) and `1px` top hairlines (`12%` ink).
- entry: each dissection card enters `y: 26px -> 0px`, `opacity: 0 -> 1`, `power4.out`, `duration: 0.75s`, `stagger: 0.08s`; SVG signal paths animate `stroke-dashoffset` from `100%` to `0%` (`duration: 0.9s`, `expo.out`).
- scrub: scrolling through cards `01–06` updates active highlight on the sticky circuit SVG (`L03`, `L12`, `L13`, `L14`, `L24→L25`, `L34`) across `0.0 -> 1.0`, `ease: none`, `scrub: 0.5s` via direct DOM attribute mutation (zero React/state loop).
- hover/pointer: hovering any dissection entry or SVG layer node pulses the corresponding circuit arc (`lerp: 0.14`, `opacity: 0.25 -> 1.0`, `0.25s`) and plays an optional muted Web Audio vernier click (`880Hz`, `0.03s` decay, gain `0.015`).
- exit/handoff: final hairline contracts `scaleX: 1 -> 0` (`0.5s`, `power3.in`) at `y: -2vh`, opacity `1 -> 0.85` into Act V colophon band.
- type hierarchy: display `Fraunces` `clamp(2.4rem, 4.8vw, 4.6rem)` leading `0.95`, italicizing one word (`Dissection`); card titles `Fraunces` `clamp(1.35rem, 2.2vw, 1.9rem)`; body `Inter` `15px` leading `1.7`; layer tags `JetBrains Mono` `10.5px` uppercase tracking `0.2em`.
- palette role: background `#F5F1E8`, ink `#141210`, accent `#FF4500`.
- degrade `<768px`: sticky SVG becomes static full-width diagram above entry `01`, alternating indents collapse to `0%`, `min-height: auto`, `padding: 8vh 6vw`.
- reduced-motion: `progress: 1`, all SVG signal paths fully drawn (`stroke-dashoffset: 0%`), all 6 entries at `opacity: 1` and `translateY(0%)`.

## SCENE 05 — Resolution / Colophon & Repository Exit (`#colophon`)
- act role: CLOSURE
- pin spine: unpinned `min-height: 70vh` | `pinSpacing: false` | `anticipatePin: 0`
- rest state: 12-col footer spread; closing monumental title cols `1–8` (`y: 60%` masked), source-file directory table cols `9–12` (`rotateZ(0.2deg)` stamped archival slip), bottom colophon bar across cols `1–12` with `1px` top hairline (`12%` ink).
- entry: title lines rise `y: 60% -> 0%`, `expo.out`, `duration: 0.95s`, `stagger: 0.08s`; file links enter `x: 16px -> 0px`, `opacity: 0 -> 1`, `power4.out`, `duration: 0.65s`, `stagger: 0.05s`.
- scrub: footer parallax watermark (`G4-E2B`, `y: -4vh -> 2vh`, `opacity: 0.05 -> 0.09`, `ease: none`, `scrub: 1s`, range `0.0 -> 1.0`).
- hover/pointer: magnetic pull on `Back to L00 ↑` and `Read dum_e.md` links (`lerp: 0.16`, max offset `8px`, `transform` only); hover-invert row highlight (`0.2s`).
- exit/handoff: page terminus; `Back to L00 ↑` scrolls via Lenis (`duration: 1.4s`, `easing: t => Math.min(1, 1.001 - Math.pow(2, -10 * t))`).
- type hierarchy: display `Fraunces` `clamp(2.8rem, 7vw, 7.2rem)` leading `0.90`, italicizing one word (`Index`); file directory `JetBrains Mono` `12px` leading `2.0`; legal/colophon micro `10px` uppercase tracking `0.25em` at `55%` opacity.
- palette role: background `#141210` (ink ground inversion for closing resolution), ink `#F5F1E8` (bone), accent `#FF4500` (vermilion).
- degrade `<768px`: single column with `8vh 6vw` padding, stamped slip `rotateZ(0deg)`, full-width directory rows (`min-height: 44px` tap target).
- reduced-motion: `progress: 1`, transforms cleared, watermark static at `opacity: 0.07`.

## GLOBAL ARCHITECTURE
- Lenis config: `duration: 1.15`, `easing: t => Math.min(1, 1.001 - Math.pow(2, -10 * t))`, `smoothTouch: false`
- Lenis ticker integration: named callback `function onLenisTick(time) { lenis.raf(time * 1000); }` registered via `gsap.ticker.add(onLenisTick)`, `gsap.ticker.lagSmoothing(0)`, cleanly removed on unload.
- Grain implementation: static `200x200` base64 PNG/WebP noise tile with `background-repeat: repeat`, `opacity: 0.04` (ZERO live SVG `feTurbulence` filters).
- WebGL Context Budget: `0` canvases (pure DOM/SVG/CSS choreography; zero GPU throttle risk on GitHub Pages & mobile Safari).
- Audio synthesis: opt-in Web Audio API vernier tick synthesizer (muted by default, toggle in HUD; click oscillator `880Hz` sine, `0.03s` exponential decay, gain `0.015`).
- Font substitutions: Google Fonts `Fraunces` (optical size + true italic), `Inter` (grotesque body), `JetBrains Mono` (indices, code, tabular data), with metric-matched fallbacks (`Georgia, serif`, `system-ui, sans-serif`, `ui-monospace, monospace`).
- Copy voice: precise mechanistic-interpretability monograph; exact recorded metrics; zero promotional clichés from the critic blocklist; zero references to `Stats.md`.
- Ambient layers: 35-layer vernier rail lerp `0.12`, optional scroll velocity skew capped at `2.5deg`, magnetic pull bounds `10px`, custom cursor ring disabled on touch (`pointer: coarse`).
