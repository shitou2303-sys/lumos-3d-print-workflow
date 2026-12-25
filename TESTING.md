# Local validation / 本地测试
This release is validated with the Codex skill frontmatter validator and the bundled unit tests. The synthetic test fixtures are generated at runtime and do not contain private product design data.

Tests include:
1. closed 10×10×10 mm cube with signed volume of 1000 mm³;
2. missing triangle (must fail closed mesh check);
3. 3MF object and build reference inventory and unchanged model hash;
4. gate rejects missing engineering production evidence and hash mismatch; a complete five-gate engineering record passes;
5. Blender reimport: two cubes at multiple explicit poses, 0.2 mm final directed clearance; wrong position with 50 mm³ overlap must fail.

These tests are software checks. No physical parts were printed for the Skill package and no real printer or slicer was operated. CI is provided but the repository has not yet been published or run on GitHub.

Private regression performed using the unchanged V1.0 STL audit: a high-resolution production-derived STL with 926,578 triangles passed the scripted topological screen (one connected component, zero boundary/nonmanifold/duplicate/degenerate faces, zero inconsistent winding edges). No actual model, proprietary dimensions, hash, or image is included in this repository.

Private regression performed using the unchanged V1.0 3MF audit: both production-derived package versions parsed successfully; the version-diff check identified the changed mesh resource and the main model document, with 56 other .model resources byte-identical. This checks resource identity, not whether those parts physically fit.
