import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from pypdf import PdfWriter
from pypdf.generic import NameObject, NumberObject, RectangleObject

from test_image_layout import image, request, layout, native_fixture

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import indesign_runtime as rt
import package_skill


class Release(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def call(self, script, *args):
        return subprocess.run([sys.executable, str(ROOT/"scripts"/script), *args],
                              cwd=self.root, capture_output=True)

    def test_evidence(self):
        plan = layout.calculate(request(image("a",2), caption_gap=2, captions=[dict(text="A",height=7,image_ids=["a"])]))
        for group, fields in (("items","page_id effective_ppi rotation shear link_missing"),
                              ("captions","overflows page_id left_aligned text image_ids")):
            for field in fields.split():
                actual = native_fixture(plan)
                del actual[group][0][field]
                self.assertFalse(layout.validate_geometry(plan,actual)["valid"],field)

    def test_labels(self):
        text = "Left: shore. Right：海湾"
        display, offsets = layout.caption_display(text)
        self.assertEqual(len(offsets),1)
        self.assertEqual(layout.restore_caption(display,offsets),text)

    def test_committed_rename_and_unlock(self):
        def git(*args):
            return subprocess.check_output(["git","-c","user.name=Fixture","-c","user.email=test@example.invalid",*args],cwd=self.root)
        git("init","-q")
        p = self.root/"a.txt"
        p.write_text("a")
        status = self.root/"status.json"
        status.write_text(json.dumps({"m":{"frozen":True,"scope":["a.txt"]}}))
        git("add",".")
        git("commit","-qm","base")
        base = git("rev-parse","HEAD").decode().strip()
        p.rename(self.root/"b.txt")
        status.write_text("{}")
        git("add",".")
        git("commit","-qm","change")
        r = self.call("check_frozen_scope.py",".","--status","status.json","--base",base)
        self.assertEqual({v["path"] for v in json.loads(r.stdout)["violations"]},{"a.txt","status.json"})

    def test_folder(self):
        p = self.root/"proof"
        p.write_text("original")
        self.call("check_frozen_scope.py","--snapshot","seal","--scope","proof").check_returncode()
        for change in [lambda:p.write_text("edit"),p.unlink]:
            change()
            self.assertFalse(json.loads(self.call("check_frozen_scope.py","--check","seal").stdout)["valid"])

    def test_pdf(self):
        w = PdfWriter()
        page = w.add_blank_page(72,144)
        page.mediabox = RectangleObject([10,20,82,164])
        page.trimbox = RectangleObject([11,22,79,160])
        page[NameObject("/UserUnit")] = NumberObject(2)
        page.rotate(90)
        def check():
            w.write(self.root/"test.pdf")
            scale = 25.4/36
            r = self.call("inspect_pdf_artwork.py","test.pdf","--rotation","90","--trim-mm",
                          str(68*scale),str(138*scale),"--edges-mm",*[str(k*scale) for k in range(1,5)])
            return json.loads(r.stdout)["valid"]
        self.assertTrue(check())
        page.artbox = RectangleObject([0,0,20,20])
        self.assertFalse(check())

    def test_include(self):
        script = self.root/"main.jsx"
        script.write_text('#include "part.jsxinc"')
        part = self.root/"part.jsxinc"
        part.write_text("old")
        before = rt.dependencies(script)
        part.write_text("new")
        self.assertNotEqual(before,rt.dependencies(script))

    def test_dead_worker(self):
        rt.atomic_json(self.root/"status.json",{"state":"RUNNING"})
        (self.root/"pid").write_text("123")
        with patch.object(rt,"alive",return_value=False):
            self.assertEqual(rt.wait_status(self.root,0)["state"],"INTERRUPTED")

    def test_tamper(self):
        rt.atomic_json(self.root/"status.json",{"state":"QUEUED"})
        rt.atomic_json(self.root/"request.json",{})
        with patch.object(rt,"execute") as run:
            rt.worker(self.root,"invalid")
            run.assert_not_called()
        self.assertEqual(rt.read_json(self.root/"status.json")["state"],"FAILED")

    def test_isolated_package(self):
        out = self.root/"test.zip"
        for profile in ("local","agensi"):
            a = package_skill.package(ROOT,out,profile)
            self.assertEqual(a,package_skill.package(ROOT,out,profile))
        with zipfile.ZipFile(out) as z:
            script = self.root/"random.py"
            script.write_bytes(z.read("scripts/image_layout.py"))
            (self.root/"request.json").write_text(json.dumps(request(image("a",2))))
            result = subprocess.check_output([sys.executable,script,"plan","request.json"],cwd=self.root)
            self.assertEqual(json.loads(result)["layout_mode"],"SINGLE_LANDSCAPE")

    def test_copy(self):
        from check_copy import inspect
        docx = self.root/"body.docx"
        with zipfile.ZipFile(docx,"w") as z:
            z.writestr("word/document.xml",'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>Low Tide</w:t></w:r></w:p></w:body></w:document>')
        mapping = {"Title":"Feature"}
        self.assertFalse(inspect(docx,{"Body":"Reading"})["valid"])
        self.assertTrue(inspect(docx,mapping,[dict(style="Feature",text="Low Tide")])["valid"])
        self.assertFalse(inspect(docx,mapping,[dict(style="Feature",text="Low tide")])["valid"])

    def test_cli_submission(self):
        script = self.root/"probe.jsx"
        script.write_text("1","utf-8-sig")
        host = {"id":"mock","path":"mock","backend":"windows-com"}
        with patch.object(rt,"state_root",return_value=self.root), patch.object(rt,"detect"), \
                patch.object(rt,"select_target",return_value=host),patch.object(rt.subprocess,"Popen") as popen:
            popen.return_value.pid = 42
            job = rt.submit(script,self.root/"jobs",None,False,"PASS")
            args = popen.call_args.args[0][2:]
            with patch.object(rt,"worker") as worker:
                rt.main(args)
                worker.assert_called_once_with(job,rt.file_hash(job/"request.json"))

    def test_five_modes(self):
        cases = json.loads((ROOT/"evaluations/cases.json").read_text("utf8"))
        for case in cases[-5:]:
            ratios = json.loads(case["prompt"].split("ratios ")[1][:-1])
            plan = layout.calculate(request(*[image(str(i),r) for i,r in enumerate(ratios)]))
            self.assertEqual(plan["layout_mode"],case["expected"][0])
            for frame,width in zip(plan["frames"],case["expected"][1:]):
                self.assertAlmostEqual(frame["width"],float(width.split("=")[1]),places=3)

    def test_caps_type(self):
        p = layout.calculate(request(image("a",2)))
        a = native_fixture(p)
        a["captions"] = None
        self.assertFalse(layout.validate_geometry(p,a)["valid"])

    @unittest.skipUnless(sys.platform=="win32","Windows junction fallback")
    def test_mac_bundle_windows_junction(self):
        import plistlib
        real = self.root/"real"
        alias = self.root/"alias"
        bundle = real/"Adobe InDesign.app"
        (bundle/"Contents").mkdir(parents=True)
        (bundle/"Contents/Info.plist").write_bytes(plistlib.dumps({
            "CFBundleIdentifier":"com.adobe.InDesign","CFBundleExecutable":"Adobe InDesign"}))
        junction = subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",
                        "New-Item -ItemType Junction -Path alias -Target (Resolve-Path real).Path | Out-Null"],
                       cwd=self.root,capture_output=True)
        if junction.returncode and b"Access is denied" in junction.stderr:
            self.skipTest("Junction creation denied")
        junction.check_returncode()
        result = subprocess.CompletedProcess([],0,f" 90 {alias/bundle.name/'Contents/MacOS/Adobe InDesign'}\n","")
        with patch.object(rt,"execute",return_value=result):
            _,running,_ = rt.mac_inventory([alias])
        self.assertEqual(running,[{"pid":90,"path":str(bundle.resolve())}])
