---
name: lumos-3d-print-workflow
description: Design, revise, split, engineer, validate, and deliver engineered physical FDM 3D-printable products from a sketch, reference, mesh, CAD or real print failure. Use for complementary mating surfaces, multicolor parts, internal connectors, print orientation, assembly animations and product readiness. 适用于3D打印设计、模型拆件、修复、卡扣榫卯、复装、切片和打样验收；不用于商品营销、宣传视频、上架、纯图片编辑。
---
# LUMOS 3D Print Workflow
Turn a design into a manufacturable, inspectable object. This engineering-only skill has six stages, from concept to engineering handoff; it does not handle marketing, listing or promotional media. Select the stages needed for the user's requested outcome; never replace an existing design with an approximation simply to make the workflow easier.

## Non-negotiable engineering gates
- Work from the latest actual model/export and preserve a separate untouched reference. Establish millimeters, scale, assembly coordinate frame, print-bed transforms and approved silhouette. Version outputs without overwriting the last accepted file.
- Split a shared solid/envelope into complementary parts, rather than independently trimming them. Close the hidden shell, preserve expressive surface details and original exterior, create deliberate reveal seams only where requested. External shadow gap is NOT missing internal contact. Build fitted hidden backing, positive location and a feasible insertion sequence.
- Every split or geometry revision must be **reimported from the delivered STL/3MF and physically represented in its assembled position** in software, not merely displayed in an exploded view. Inspect the six orthographic views, underside, close-up interfaces, and cuts through each important mating plane. Compare to the original envelope. Check outer voids, unwanted intersections, disconnected parts, openings, face/texture alignment, and clearance. Verify insertion/removal path (not just final pose).
- A closed mesh is not proof of fit. A pretty render is not proof of printability. A successful slice is not proof of first-piece fit. Digital checks, slicer checks, physical checks and production release are separate gates. Use measured, stated evidence; report pending tests explicitly. On failed checks, fix and rerun from actual exports.
- Preserve functional intentions: distinct color regions, visible seam, concealed support/contact, cable/magnet/hardware access, real assembly order, smooth planar mating areas. Do not silently change dimensions, function, exposed silhouette or material. Preserve unmodified meshes byte-for-byte when possible.
- Deliver requested outputs and, for an engineering split unless the user requests otherwise, a numbered part list, exploded and assembly animations (actual geometry, no deformation), assembly preview and QA report. If only a small replacement is needed, provide a separately printable replacement while leaving old usable pieces untouched.

## 1. Concept and product brief / 创意与需求
Read [concept brief](references/concept-brief.md). Establish function, dimensions, appearance, material/process, measured hardware, requirements and acceptance metrics. Separate concept renders from geometry. Preserve user-approved requirements and identify which dimensions still need measurement.

## 2. Master geometry and DFM / 工程建模
Read [design-to-print](references/design-to-print.md). Select native CAD for precision interfaces, Blender/mesh workflow for organic geometry, parametric CAD for repeated parts. Use permitted AI mesh only as a starting shape; never assume it is printable. Preserve editable native source and an intact, immutable assembled reference.

## 3. Split and mechanical assembly / 拆件与结构
Read [split-and-assembly](references/split-and-assembly.md) for organic multicolor parts, connectors, movable joints, hollow lighting, sleeves, base nesting and robust assembly. Preserve original design and check full insertion trajectory. If new hardware is unknown, use a labeled reference dimension and print a small test coupon; don't claim verified fit.

## 4. Digital reassembly and QA / 数字复装验收
Read [validation](references/validation.md). Run the bundled scripts where applicable; use actual export bytes, not screenshots.
- `python scripts/mesh_audit.py part.stl --output mesh.json`: STL topology, dimensions and SHA-256; nonzero exit for failed checks.
- `python scripts/inspect_3mf.py project.3mf --output inventory.json`: package inventory, mesh resource hashes and explicit build transformations; optional `--previous old.3mf` for localized edits. A package PASS is not geometric fit.
- `blender -b -t 2 --python-exit-code 1 --python scripts/assembly_audit.py -- --manifest assembly.json --output fit.json`: STL reimport, declared assembly transforms, gap probes and optional volumetric overlap checks at explicit poses. The manifest uses mm and is described in validation.md. Declare all critical pairs/poses, or coverage is incomplete.
- `python scripts/release_gate.py evidence.json`: reject production release if required engineering gates are absent, failed, or unverified. Do not mark a gate passed just to satisfy this command.

For high-poly data, process in batches; retain native resource mapping and do not simplify production mesh without approval. When a direct format or tool is unsupported, convert/export with an appropriate tool, verify geometry and transforms, and document the limitation.

## 5. Slicing and physical first article / 切片与首件
Read [slicing-and-first-article](references/slicing-and-first-article.md). Use actual Bambu Studio/OrcaSlicer or requested slicer and printer/material profile when available. Actual slicing, physical fit and functional heat/electrical safety testing require evidence from those tests. Do not produce or dispatch prints without authorization.

## 6. Engineering delivery and iteration / 工程交付与迭代
Read [handoff](references/handoff.md) and [failure-loop](references/failure-loop.md). Deliver requested native source, STL/3MF, named parts, assembly views, exploded and reassembly animations, replacement parts when appropriate, print settings and QA records. Use [project template](assets/project-record.json) and [gate template](assets/evidence-template.json) to track dimensions, assumptions, SHA-256, versions, test outcomes and blockers.
Keep private project geometry, customer data, logos, photos, credentials and costs outside public repositories. Public examples use synthetic geometry. Never print, purchase, upload, publish or certify without the user's applicable authorization and real evidence.
