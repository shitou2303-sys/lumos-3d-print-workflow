#!/usr/bin/env python3
"""Check explicit evidence records for an engineering / print-ready / production handoff."""
import argparse, hashlib, json, sys
from pathlib import Path
TARGETS={"engineering":("design","mesh","assembly"),
         "print-ready":("design","mesh","assembly","slice"),
         "production":("design","mesh","assembly","slice","physical")}
def check(path,target):
    p=Path(path); obj=json.loads(p.read_text(encoding="utf-8")); gates=obj.get("gates",{})
    blocked=[]
    for key in TARGETS[target]:
        g=gates.get(key,{})
        if g.get("status")!="pass": blocked.append(f"{key}: {g.get('status','missing')}"); continue
        ev=g.get("evidence",[])
        if not isinstance(ev,list) or not ev: blocked.append(f"{key}: no evidence");continue
        for e in ev:
            if not isinstance(e,dict): blocked.append(f"{key}: evidence must be an object");continue
            if e.get("path"):
                f=(p.parent/e["path"]).resolve()
                if not f.is_file(): blocked.append(f"{key}: missing file {e['path']}");continue
                if e.get("sha256"):
                    with f.open("rb") as stream: digest=hashlib.file_digest(stream,"sha256").hexdigest() if hasattr(hashlib,"file_digest") else hashlib.sha256(stream.read()).hexdigest()
                    if digest.lower()!=e["sha256"].lower(): blocked.append(f"{key}: hash mismatch")
            elif not all(isinstance(e.get(k),str) and e[k].strip() for k in ("record","tester","date")):
                blocked.append(f"{key}: require path or explicit record/tester/date")
    return {"project":obj.get("project"),"target":target,"status":"blocked" if blocked else "recorded-gates-pass","blockers":blocked,
            "limitations":"Checks declared evidence presence/hash, not its adequacy or truth. Human engineering and physical inspection remain required."}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("record");p.add_argument("--target",choices=TARGETS,default="production");a=p.parse_args()
    try: r=check(a.record,a.target)
    except Exception as e: r={"status":"error","error":str(e)}
    print(json.dumps(r,ensure_ascii=False,indent=2));return 0 if r["status"]=="recorded-gates-pass" else 1
if __name__=="__main__": sys.exit(main())
