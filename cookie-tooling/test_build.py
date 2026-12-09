"""Regression tests for the V05 source, parser contract and exported meshes."""
import copy
import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
import trimesh

from build import ROOT, source_checks
from fixture import NS, load_svg, path_region, configure_geometry


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((ROOT/"config/gingerbread-v05.json").read_text())
        cls.svg=ROOT/cls.cfg["source_svg"]
        cls.target=json.loads((ROOT/"docs/source-validation.json").read_text())
        cls.cutters,cls.layers=load_svg(cls.svg,cls.cfg)

    def test_original_vectors(self):
        self.assertEqual(sha256(self.svg.read_bytes()).hexdigest(),self.target["source_sha256"])
        measurements=source_checks(self.cfg,self.cutters,self.layers)
        insert=measurements["inlays"][0]
        for a,b in [
            (measurements["main_opening_mm"],"main_opening_mm"),(measurements["backing_mm"],"embosser_backing_mm"),
            (measurements["backing_clearance_mm"],"main_clearance_min_mm"),(insert["opening_mm"],"bow_opening_mm"),
            (insert["boss_mm"],"bow_boss_mm"),(insert["clearance_mm"],"inlay_clearance_min_mm"),
            (measurements["source_wall_min_mm"][0],"main_wall_min_mm"),(measurements["source_wall_min_mm"][1],"bow_wall_min_mm")]:
            np.testing.assert_allclose(a,self.target[b],rtol=0,atol=.002)
        self.assertEqual(self.layers[1].region.intersection(self.layers[2].region).area,0)
        self.assertTrue(self.layers[2].region.covers(self.layers[3].region))

    def test_parameter_overrides_preserve_master(self):
        cfg=copy.deepcopy(self.cfg)
        cfg["embosser"].update(clearance_per_side=.55,inlay_boss_end_z=5.9)
        cfg["inlays"][0]["clearance_per_side"]=.25
        cutters,layers=configure_geometry(self.cutters,self.layers,cfg)
        result=source_checks(cfg,cutters,layers)
        self.assertAlmostEqual(result["backing_clearance_mm"],.55,delta=.002)
        self.assertAlmostEqual(result["inlays"][0]["clearance_mm"],.25,delta=.002)
        self.assertEqual(layers[3].start,5.9)
        self.assertEqual(self.layers[3].start,5.8)

    def test_detect_invalid_depth_stack(self):
        cfg=copy.deepcopy(self.cfg)
        cfg["embosser"]["guide_length"]+=1
        with self.assertRaisesRegex(ValueError,"stop stack"):
            source_checks(cfg,self.cutters,self.layers)

    def test_unsupported_curve(self):
        path=ET.fromstring('<path xmlns="http://www.w3.org/2000/svg" fill-rule="evenodd" d="M0,0 C1,3 2,5 4,0 Z"/>')
        with self.assertRaises(ValueError):
            path_region(path)

    def test_no_inlays_and_changed_layout(self):
        cfg=copy.deepcopy(self.cfg)
        cfg["inlays"]=[]
        tree=ET.parse(self.svg)
        root=tree.getroot()
        root.remove(root.find(f"{NS}g[@id='bow_cutter']"))
        root.find(f"{NS}g[@id='integrated_embosser']").set("transform","translate(90 15)")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"alternate.svg"
            tree.write(path)
            cutters,layers=load_svg(path,cfg)
        self.assertEqual(len(cutters),1)
        self.assertTrue(layers[0].region.equals(self.layers[0].region))

    def test_print_orientation_and_heights(self):
        folder=ROOT/"releases/01-gingerbread-v05"
        for name,h in [("01_main_cutter",15),("02_integrated_embosser",15.2),("03_bow_cutter",10)]:
            m=trimesh.load_mesh(folder/(name+".stl"))
            self.assertTrue(m.is_volume)
            np.testing.assert_allclose(m.bounds[:,2],[0,h],atol=.0001)


if __name__=="__main__":
    unittest.main()

