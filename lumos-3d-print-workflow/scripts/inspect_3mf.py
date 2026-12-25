#!/usr/bin/env python3
"""Read 3MF package metadata and resource hashes; not a geometric validator."""
import argparse, hashlib, json, posixpath, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
def local(tag): return tag.rsplit("}",1)[-1]
def attr(el, name): return next((v for k,v in el.attrib.items() if local(k)==name),None)
def safe_ref(base, ref):
    name=posixpath.normpath(ref.lstrip("/") if ref.startswith("/") else posixpath.join(posixpath.dirname(base),ref))
    if name.startswith("../") or name == "..": raise ValueError("escaping model reference")
    return name
def scan(path):
    models={}; failures=[]
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        if len(names)!=len(set(names)): raise ValueError("duplicate ZIP paths")
        for n in names:
            if n.startswith("/") or ".." in n.split("/") or "\\" in n: raise ValueError("unsafe ZIP path")
        for n in names:
            if not n.lower().endswith(".model"): continue
            info=z.getinfo(n)
            if info.file_size>1_000_000_000: raise ValueError("model XML exceeds 1 GB; inspect using native tool")
            digest=hashlib.sha256(); objects={}; refs=[]; builds=[]; model_unit=None
            # stream XML; clear mesh vertex/triangle elements, avoiding large element trees
            with z.open(n) as raw:
                class HashReader:
                    def read(self,size=-1):
                        b=raw.read(size); digest.update(b); return b
                stack=[]; curr=None
                for event, el in ET.iterparse(HashReader(),events=("start","end")):
                    tag=local(el.tag)
                    if event=="start":
                        stack.append(el)
                        if tag=="model": model_unit=el.get("unit","millimeter")
                        elif tag=="object":
                            curr=el.get("id")
                            if not curr or curr in objects: failures.append(f"{n}: invalid or duplicate object id {curr}")
                            objects[curr]={"vertices":0,"triangles":0,"components":[]}
                        continue
                    if tag in ("vertex","triangle") and curr in objects:
                        objects[curr]["vertices" if tag=="vertex" else "triangles"]+=1
                    elif tag in ("component","item"):
                        target=attr(el,"path")
                        dest=safe_ref(n,target) if target else n
                        r={"object_id":el.get("objectid"),"model":dest,"transform":el.get("transform")}
                        refs.append(r)
                        if tag=="item": builds.append(r)
                        elif curr in objects: objects[curr]["components"].append(r)
                    elif tag=="object": curr=None
                    stack.pop()
                    if stack: stack[-1].remove(el)
                    el.clear()
            models[n]={"sha256":digest.hexdigest(),"unit":model_unit,"objects":objects,"build":builds,"references":refs}
        if not models: failures.append("no model resources")
        if not any(m["build"] for m in models.values()): failures.append("no build items")
        for n,m in models.items():
            for r in m["references"]:
                if r["model"] not in models or r["object_id"] not in models[r["model"]]["objects"]:
                    failures.append(f"{n}: unresolved {r}")
    return {"file":str(path),"status":"fail" if failures else "pass","failures":failures,"models":models,
            "limitations":"Package/model reference screening only. No true geometry, transform correctness, extension fidelity, assembly or print validation."}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");p.add_argument("--previous");p.add_argument("--output");a=p.parse_args()
    try:
        r=scan(a.file)
        if a.previous:
            old=scan(a.previous)
            if old["status"]!="pass": r["previous_status"]="fail"
            m=r["models"];o=old["models"]; common=set(m)&set(o)
            r["comparison"]={"added":sorted(set(m)-set(o)),"removed":sorted(set(o)-set(m)),
                             "changed":sorted(k for k in common if m[k]["sha256"]!=o[k]["sha256"]),
                             "unchanged":sorted(k for k in common if m[k]["sha256"]==o[k]["sha256"])}
    except Exception as e: r={"status":"error","error":str(e)}
    s=json.dumps(r,indent=2,ensure_ascii=False)
    if a.output: Path(a.output).write_text(s,encoding="utf-8")
    else: print(s)
    return 0 if r["status"]=="pass" else 1
if __name__=="__main__": sys.exit(main())
