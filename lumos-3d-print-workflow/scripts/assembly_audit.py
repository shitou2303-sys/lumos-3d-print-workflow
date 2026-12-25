"""Run under Blender CLI. Explicit pair/pose volume intersection and directed ray probes."""
import argparse, json, math, sys, hashlib
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

def transform(value):
    m=Matrix(value) if value is not None else Matrix.Identity(4)
    if len(m)!=4 or len(m[0])!=4 or not all(math.isfinite(x) for row in m for x in row): raise ValueError("invalid 4x4 matrix")
    if any(abs(m[3][i]-(1 if i==3 else 0))>1e-7 for i in range(4)) or abs(m.determinant())<1e-12: raise ValueError("invalid affine transform")
    return m
def import_stl(path):
    prior=set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=str(path),global_scale=1.0,use_scene_unit=False)
    new=[o for o in bpy.data.objects if o not in prior and o.type=="MESH"]
    if len(new)!=1: raise ValueError("expected one mesh object per STL")
    obj=new[0]; base=obj.matrix_world.copy()
    obj.data.transform(base);obj.matrix_world=Matrix.Identity(4)
    if not obj.data.polygons: raise ValueError("empty mesh")
    return obj
def mesh_bvh(obj):
    vs=[obj.matrix_world@v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(vs,[p.vertices[:] for p in obj.data.polygons],all_triangles=True)
def world_bbox(obj):
    v=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    return tuple(min(x[i] for x in v) for i in range(3)),tuple(max(x[i] for x in v) for i in range(3))
def volume(obj):
    bm=bmesh.new()
    try:
        bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
        return abs(bm.calc_volume(signed=True))
    finally: bm.free()
def intersect(a,b):
    alo,ahi=world_bbox(a);blo,bhi=world_bbox(b)
    if any(min(ahi[i],bhi[i])<max(alo[i],blo[i]) for i in range(3)):
        return 0.0,"disjoint-aabb"
    copy=a.copy();copy.data=a.data.copy();bpy.context.collection.objects.link(copy)
    try:
        bpy.ops.object.select_all(action="DESELECT")
        copy.select_set(True);bpy.context.view_layer.objects.active=copy
        mod=copy.modifiers.new("QA intersection","BOOLEAN");mod.operation="INTERSECT";mod.solver="EXACT";mod.object=b
        bpy.ops.object.modifier_apply(modifier=mod.name)
        if len(copy.modifiers): raise ValueError("boolean not applied")
        v=volume(copy)
        if not math.isfinite(v): raise ValueError("nonfinite intersection")
        return v,"Blender EXACT boolean"
    finally:
        mesh=copy.data;bpy.data.objects.remove(copy,do_unlink=True)
        if mesh.users==0: bpy.data.meshes.remove(mesh)
def run(path):
    src=json.loads(path.read_text(encoding="utf-8")); bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    parts={}; matrices={}; hashes={}
    for part in src["parts"]:
        key=part["id"]
        if key in parts: raise ValueError("duplicate part id")
        f=(path.parent/part["file"]).resolve()
        parts[key]=import_stl(f);matrices[key]=transform(part.get("matrix"));parts[key].name=key
        with f.open("rb") as ff: hashes[key]=hashlib.file_digest(ff,"sha256").hexdigest() if hasattr(hashlib,"file_digest") else hashlib.sha256(ff.read()).hexdigest()
    if not parts or not src.get("poses"): raise ValueError("empty parts/poses")
    out=[]
    for pose in src["poses"]:
        for key in pose.get("overrides",{}):
            if key not in parts: raise ValueError(f"unknown part {key}")
        for key,obj in parts.items():
            obj.matrix_world=transform(pose["overrides"][key]) if key in pose.get("overrides",{}) else matrices[key]
        bpy.context.view_layer.update()
        res={"name":pose["name"],"pairs":[],"probes":[]}
        for pair in pose.get("pairs",[]):
            e=dict(pair)
            try:
                if pair["a"]==pair["b"]: raise ValueError("self pair")
                limit=float(pair["max_overlap_mm3"])
                if not math.isfinite(limit) or limit<0: raise ValueError("invalid limit")
                v,method=intersect(parts[pair["a"]],parts[pair["b"]]);e.update(overlap_mm3=v,method=method,status="pass" if v<=limit else "fail")
            except Exception as exc: e.update(status="error",error=str(exc))
            res["pairs"].append(e)
        bvhs={}
        for probe in pose.get("probes",[]):
            e=dict(probe)
            try:
                key=probe["part"]
                if key not in bvhs: bvhs[key]=mesh_bvh(parts[key])
                direction=Vector(probe["direction"]);origin=Vector(probe["origin"])
                lo,hi=float(probe["min_mm"]),float(probe["max_mm"])
                if len(direction)!=3 or len(origin)!=3 or not all(math.isfinite(x) for x in (*direction,*origin,lo,hi)) or direction.length==0 or lo<0 or hi<lo: raise ValueError("invalid probe")
                location,normal,idx,distance=bvhs[key].ray_cast(origin,direction.normalized())
                e.update(distance_mm=distance,status="pass" if distance is not None and lo<=distance<=hi else "fail")
            except Exception as exc: e.update(status="error",error=str(exc))
            res["probes"].append(e)
        checks=res["pairs"]+res["probes"];res["status"]="pass" if checks and all(c["status"]=="pass" for c in checks) else "fail"
        out.append(res)
    return {"status":"pass" if all(p["status"]=="pass" for p in out) else "fail","parts_sha256":hashes,"poses":out,
            "limitations":"Sampled declared pairs and ray distances only. No continuous path guarantee, wall thickness or physical fit. Boolean requires valid closed input; inspect coplanar and thin regions separately."}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--manifest",required=True);p.add_argument("--output",required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    try:r=run(Path(a.manifest))
    except Exception as e:r={"status":"error","error":str(e)}
    Path(a.output).write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Assembly audit:",r["status"])
    if r["status"]!="pass": raise SystemExit(1)
if __name__=="__main__": main()
