import json, pathlib, unittest, sys, re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from build import norm, localized, ROOT
class TestLocalization(unittest.TestCase):
 def test_norm(self):
  self.assertEqual(norm('怪物的技能附加 2 次連鎖'),'怪物的技能附加次連鎖')
  self.assertEqual(norm('Players have {0}% less Armour'),'playershavelessarmour')
 def test_localized_keeps_key(self):
  self.assertEqual(localized('items_class = "Item Class:"; comment',{'items_class':'物品種類:'}),'items_class = "物品種類:"; comment')
 def test_duplicate_key(self):
  self.assertEqual(localized('x = "us"\nx = "modifiers"',{"x":{"us":"tw"}}),'x = "tw"\nx = "modifiers"')
 def test_fallback(self):
  self.assertEqual(localized('missing = "English"',{}),'missing = "English"')
 def test_placeholders(self):
  d=json.loads((ROOT/'locales/map-labels.json').read_text(encoding='utf-8'))
  self.assertEqual(len(d),197)
  for e,z in d.items(): self.assertEqual(e.count('%'),z.count('%'),e)
 def test_rf_unknown(self):
  d=json.loads((ROOT/'profiles/rf-ssf.json').read_text(encoding='utf-8'))
  self.assertEqual(d['ranks']['000'],4)
  self.assertTrue(all(1<=v<=4 for v in d['ranks'].values()))
if __name__=='__main__':unittest.main()
