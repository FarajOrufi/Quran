# Prototype Instructions

## Project reference and current scope

- Read `../PROJECT_BIBLE.md` before changing this site. The journey, order, miracles, and tree use Islamic sources only (Quran, authentic Sunnah, attributed Islamic scholarship). Never derive their facts from Christian sources or comparison tables. Christianity belongs to a separate future page and dataset.
- Distinguish direct kinship, ancestry across generations, chronology, and contemporaneity. Do not assert a complete agreed chronology or genealogy when sources document uncertainty.
- Show multiple sourced events using natural-color 3D object scenes, each 3–9 seconds, followed by a fade. The hoopoe flies with moving wings for 5–9 seconds; Moses' staff visibly transforms into a moving snake over a longer scene. Keep prophetic names and honorifics legible and fixed throughout.
- Preserve classifications, actor qualifications, and evidence for the currently visible event. No representations of prophets or angels; do not invent a miracle for missing evidence.
- Provide manual navigation and pause; stop rendering/timers offscreen, behind dialogs, and in hidden tabs. Reduced motion uses a static scene and manual navigation.
- Publishing authorization, 15 December 2026: finish circle layout on desktop and mobile, clean and verify the code, commit, verify the push to FarajOrufi/Quran, then redeploy the existing quranvs Vercel project. Complete and verify each stage before the next. Do not touch any other project.

## Camel design

For Salih's camel, keep the local scene position and a right-facing walk. Use warm honey and copper fur, one hump, and no tack, ornaments or cargo. The user selected this style and animation approach for all journey scenes. Use natural-color layered artwork and event-specific Canvas motion, with matching static evidence images. These are illustrated scenes with dimensional shading. Keep the project bible read-only during this work.

## Approved Arabic name layout

- Keep every prophet's name optically centered inside the circular stage; size names using the rendered Arabic glyph dimensions rather than character count.
- Reserve a separate, clearly legible row for «عليه السلام» or «صلى الله عليه وسلم» for every name, including long names, on desktop and mobile. Names, honorifics, and symbol buttons must not overlap.
- Match the illustration circle's proportions and placement on desktop and mobile: a square disc at 40% of the name stage, centered at 75% of its width with its top at 80% of its height. Keep readable controls inside the viewport and enough space for the longest event titles.

Run the local server yourself and open the preview in the browser available to this environment. Do not give the user server-start instructions when you can run it.

Before making substantial visual changes, use the Product Design plugin's `get-context` skill when the visual source is unclear or no longer matches the current goal. When the user gives durable prototype-specific design feedback, preferences, or decisions, record them in `AGENTS.md`.

When implementing from a selected generated mock, treat that image as the source of truth for layout, component anatomy, density, spacing, color, typography, visible content, and hierarchy.

Build app UI in `src/`. Keep `.openai/hosting.json`, `worker/index.js`, `scripts/prepare-sites-build.mjs`, and `tests/sites-worker.test.mjs` intact so the same local prototype can be handed to Sites. Before a Sites handoff, run `npm run build` and `npm run test:sites`; the build must leave `dist/client/index.html`, `dist/server/index.js`, and `dist/.openai/hosting.json`.
