import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/"lumos-3d-print-workflow"/"scripts"
class TestWorkflow(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.d=Path(self.temp.name)
        subprocess.run([sys.executable,str(S/"make_demo.py"),str(self.d)],check=True)
    def tearDown(self): self.temp.cleanup()
    def cmd(self,name,*args,expected=0):
        r=subprocess.run([sys.executable,str(S/name),*map(str,args)],text=True,capture_output=True)
        self.assertEqual(r.returncode,expected,r.stdout+r.stderr);return json.loads(r.stdout)
    def test_closed(self):
        r=self.cmd("mesh_audit.py",self.d/"a.stl")
        self.assertEqual(r["components"],1);self.assertEqual(r["dimensions_mm"],[10,10,10]);self.assertAlmostEqual(r["signed_component_volumes_mm3"][0],1000)
    def test_open(self):
        r=self.cmd("mesh_audit.py",self.d/"open.stl",expected=1);self.assertEqual(r["status"],"fail");self.assertGreater(r["boundary_edges"],0)
    def test_3mf(self):
        r=self.cmd("inspect_3mf.py",self.d/"cube.3mf","--previous",self.d/"cube.3mf")
        self.assertEqual(r["models"]["3D/3dmodel.model"]["objects"]["1"]["triangles"],12);self.assertEqual(r["comparison"]["unchanged"],["3D/3dmodel.model"])
    def test_gate(self):
        r=self.cmd("release_gate.py",self.d/"evidence-pending.json",expected=1);self.assertIn("physical: missing",r["blockers"]);self.assertFalse(any("commercial" in b for b in r["blockers"]))
        obj={"project":"synthetic","gates":{k:{"status":"pass","evidence":[{"path":"a.stl"}]} for k in ("design","mesh","assembly")}}
        f=self.d/"record.json";f.write_text(json.dumps(obj))
        self.assertEqual(self.cmd("release_gate.py",f,"--target","engineering")["status"],"recorded-gates-pass")
        obj["gates"].update({k:{"status":"pass","evidence":[{"path":"a.stl"}]} for k in ("slice","physical")})
        f.write_text(json.dumps(obj))
        self.assertEqual(self.cmd("release_gate.py",f,"--target","production")["status"],"recorded-gates-pass")
        obj["gates"]["mesh"]["evidence"][0]["sha256"]="00";f.write_text(json.dumps(obj))
        self.assertEqual(self.cmd("release_gate.py",f,"--target","engineering",expected=1)["status"],"blocked")
    @unittest.skipUnless(shutil.which("blender"),"Blender not installed")
    def test_assembly(self):
        for n,status in [("assembly-pass","pass"),("assembly-fail","fail")]:
            output=self.d/(n+"-result.json")
            r=subprocess.run(["blender","-b","-t","2","--python-exit-code","1","--python",str(S/"assembly_audit.py"),"--","--manifest",str(self.d/(n+".json")),"--output",str(output)],capture_output=True,text=True)
            self.assertTrue(output.exists(),r.stdout+r.stderr)
            result=json.loads(output.read_text());self.assertEqual(result["status"],status,result)
            if status=="pass":
                self.assertEqual(r.returncode,0);self.assertAlmostEqual(result["poses"][-1]["probes"][0]["distance_mm"],.2,places=3)
            else:
                self.assertNotEqual(r.returncode,0);self.assertAlmostEqual(result["poses"][0]["pairs"][0]["overlap_mm3"],50,places=2)
if __name__=="__main__":unittest.main()
