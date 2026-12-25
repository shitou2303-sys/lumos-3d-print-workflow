#!/usr/bin/env python3
"""Generate synthetic two-part coupons and passing/failing QA fixtures (no proprietary models)."""
import argparse, json, struct, zipfile
from pathlib import Path
# outward-oriented cube triangles
FACES=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
VERTS=[(0,0,0),(10,0,0),(10,10,0),(0,10,0),(0,0,10),(10,0,10),(10,10,10),(0,10,10)]
def write_stl(path,faces):
    with path.open("wb") as f:
        f.write(b"LUMOS synthetic cube".ljust(80,b" ")+struct.pack("<I",len(faces)))
        for tri in faces: f.write(struct.pack("<12fH",0,0,0,*(n for i in tri for n in VERTS[i]),0))
def matrix(x): return [[1,0,0,x],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
def pose(name,x,lo,hi):
    return {"name":name,"overrides":{"B":matrix(x)},
            "pairs":[{"a":"A","b":"B","max_overlap_mm3":0.0001}],
            "probes":[{"part":"B","origin":[10,5,5],"direction":[1,0,0],"min_mm":lo,"max_mm":hi}]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("outdir");d=Path(p.parse_args().outdir);d.mkdir(parents=True,exist_ok=True)
    write_stl(d/"a.stl",FACES);write_stl(d/"b.stl",FACES);write_stl(d/"open.stl",FACES[:-1])
    base={"parts":[{"id":"A","file":"a.stl"},{"id":"B","file":"b.stl"}]}
    for name,poses in {"assembly-pass":[pose("approach",15,4.99,5.01),pose("final-0.2mm-gap",10.2,.19,.21)],
                       "assembly-fail":[pose("interference",9.5,.19,.21)]}.items():
        (d/(name+".json")).write_text(json.dumps(dict(base,poses=poses),indent=2),encoding="utf-8")
    v="".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x,y,z in VERTS)
    t="".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in FACES)
    model=f'<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="1" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object></resources><build><item objectid="1"/></build></model>'
    with zipfile.ZipFile(d/"cube.3mf","w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/></Types>')
        z.writestr("_rels/.rels",'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model",model)
    (d/"evidence-pending.json").write_text(json.dumps({"project":"synthetic demo","gates":{"design":{"status":"pass","evidence":[{"record":"10mm cube fixture design","tester":"synthetic test","date":"2026-12-25"}]}}},indent=2))
if __name__=="__main__": main()
