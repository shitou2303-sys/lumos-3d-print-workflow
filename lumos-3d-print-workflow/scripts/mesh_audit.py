#!/usr/bin/env python3
"""Deterministic STL mesh screening. Units assumed mm."""
import argparse, hashlib, json, struct, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def load(path):
    data = Path(path).read_bytes()
    if len(data) >= 84 and len(data) == 84 + 50 * struct.unpack_from("<I", data, 80)[0]:
        dtype = np.dtype([("normal","<f4",(3,)),("verts","<f4",(3,3)),("attr","<u2")])
        return np.frombuffer(data, dtype=dtype, offset=84)["verts"].astype(np.float64), data
    try:
        rows = [list(map(float, line.split()[1:4])) for line in data.decode("ascii").splitlines()
                if line.strip().lower().startswith("vertex ")]
        return np.asarray(rows, dtype=float).reshape(-1,3,3), data
    except Exception as exc:
        raise ValueError("not a supported STL") from exc

def audit(path, weld=1e-5, expected_components=1):
    if not np.isfinite(weld) or weld <= 0 or expected_components < 1: raise ValueError("invalid tolerance/components")
    tr, data = load(path)
    if not len(tr) or not np.isfinite(tr).all(): raise ValueError("empty/nonfinite mesh")
    xyz = tr.reshape(-1,3)
    if np.max(np.abs(xyz)) / weld >= 2**62: raise ValueError("quantization overflow")
    quant = np.rint(xyz/weld).astype(np.int64)
    uq, ix = np.unique(quant, axis=0, return_inverse=True)
    face = ix.reshape(-1,3)
    degen = ((face[:,0]==face[:,1])|(face[:,1]==face[:,2])|(face[:,2]==face[:,0])|
             (np.linalg.norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]),axis=1) <= weld*weld))
    verts = uq.astype(float)*weld
    directed = np.concatenate([face[:,[0,1]],face[:,[1,2]],face[:,[2,0]]])
    edges = np.sort(directed,axis=1)
    eu, index, counts = np.unique(edges,axis=0,return_inverse=True,return_counts=True)
    signs = np.where(directed[:,0]<directed[:,1],1,-1)
    wind = np.bincount(index,weights=signs,minlength=len(eu))
    same = int(np.sum((counts==2)&(wind!=0)))
    duplicate = int(len(face)-len(np.unique(np.sort(face,axis=1),axis=0)))
    graph = coo_matrix((np.ones(len(eu),dtype=np.int8),(eu[:,0],eu[:,1])),shape=(len(verts),len(verts))).tocsr()
    n, labels = connected_components(graph, directed=False)
    # Translate to local origin for numerically stable signed volumes.
    t = tr - xyz.mean(axis=0)
    vol = np.einsum("ij,ij->i",t[:,0],np.cross(t[:,1],t[:,2]))/6
    comp_vol=np.bincount(labels[face[:,0]],weights=vol,minlength=n)
    result = dict(file=str(path),sha256=hashlib.sha256(data).hexdigest(),units="mm (assumed)",weld_mm=weld,
                  triangles=len(tr),vertices=len(verts),bbox_mm=[xyz.min(axis=0).tolist(),xyz.max(axis=0).tolist()],
                  dimensions_mm=np.ptp(xyz,axis=0).tolist(),components=int(n),expected_components=expected_components,
                  degenerate_faces=int(degen.sum()),duplicate_faces=duplicate,boundary_edges=int((counts==1).sum()),
                  nonmanifold_edges=int((counts>2).sum()),inconsistent_winding_edges=same,
                  signed_component_volumes_mm3=comp_vol.tolist())
    errors=[k for k in ("degenerate_faces","duplicate_faces","boundary_edges","nonmanifold_edges","inconsistent_winding_edges") if result[k]]
    if n != expected_components: errors.append("unexpected_components")
    if np.any(comp_vol<=0): errors.append("nonpositive_component_volume")
    result.update(status="fail" if errors else "pass",failures=errors,
                  limitations="No self-intersection, thickness, assembly, slicer or physical test. Components are vertex-connected; touching shells require separate inspection.")
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file");p.add_argument("--weld-mm",type=float,default=1e-5);p.add_argument("--expected-components",type=int,default=1);p.add_argument("--output")
    a=p.parse_args()
    try: r=audit(a.file,a.weld_mm,a.expected_components)
    except Exception as exc: r={"status":"error","error":str(exc)}
    s=json.dumps(r,ensure_ascii=False,indent=2)
    if a.output: Path(a.output).write_text(s,encoding="utf-8")
    else: print(s)
    return 0 if r["status"]=="pass" else 1
if __name__=="__main__": sys.exit(main())
