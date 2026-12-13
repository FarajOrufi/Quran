# Name and honorific layout review

Scope: the requested name centering and honorific legibility correction, not final acceptance of the entire website.

## Changes

- Arabic names are fitted using Amiri glyph ink dimensions, including ascenders and descenders, and optically centered inside the library circular orbit.
- The honorific has its own row, clear spacing, and a stronger readable weight. Muhammad's honorific is displayed in full.
- Mobile symbol controls sit below the honorific. The rotated SVG overflow and progress-rail overflow were removed.

## Browser evidence

- Desktop: 1440 × 1000 CSS px, all 25 names checked. No circle-containment failures, name/honorific overlaps, symbol/honorific overlaps, or horizontal overflow. Minimum name-to-honorific gap: 42px. Screenshot: `name-layout-desktop.jpg`; measured results: `name-layout-desktop.json`.
- Mobile: 390 × 844 CSS px, all 25 names checked. No circle-containment failures, name/honorific overlaps, symbol/honorific overlaps, or horizontal overflow. Minimum name-to-honorific gap: 25px. Screenshot: `name-layout-mobile.jpg`.
- Representative visual checks: Noah, Dhu al-Kifl, Ismail, and Muhammad.
- Production build completed successfully after the correction.
- Reference Quran files and derived quotations were not changed by this layout correction; project integrity and UI derivation checks passed.

Earlier findings corrected: clipped/oversized names, insufficient separation of Arabic descenders, a mobile symbol overlapping the long honorific, and horizontal overflow from the rotated ornament and rail controls.

final result: passed
