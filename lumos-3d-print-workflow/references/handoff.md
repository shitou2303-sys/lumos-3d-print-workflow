# Stage 6 — Engineering handoff and iteration / 工程交付与迭代
When the user asks for a finished printable model, deliver according to actual work completed:
- Native editable CAD/BLEND or parametric files plus the assembled master with correct transforms. Separate per-part STL and native multi-plate 3MF, part IDs/colors/material and orientation; retain unaffected geometry/plates when revising.
- Numbered BOM, assembly diagram/order, fitting direction, magnet polarity, fastener and wire installation and service access. Include dimensions and intentional reveal vs hidden fit.
- Engineering images: actual rebuilt six orthographic views (front, back, left, right, top, bottom), 3/4, interface detail/section, before-after for repair. They are verification evidence, not advertisements.
- Actual rigid-part exploded and reassembly animations, correct installation order and directions, no shape morph. If exporting film is unsupported, supply editable animation timeline and state clearly that MP4 is pending. 
- QA report: source hash/version, changed parts, mesh and assembly results/coverage, real slicer profiles and outputs when tested, physical validation outcome and remaining blockers. Provide a smaller replacement STL or plate if only one item needs reprint.
- Save a version changelog with exact changed resources, reasons, expected and observed outcomes. If user supplies bad print photos or actual measurements, follow failure-loop.md. Keep separate visual and mechanical checks, and mark production pending until real critical checks pass.
This handoff is engineering only; it does not include advertising, commercial images, promotional videos, marketplace uploads or business launch.
