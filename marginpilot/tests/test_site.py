import importlib.util
import json
import math
import pathlib
import unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("mpmanager", ROOT/"agent/manager.py")
mp = importlib.util.module_from_spec(sp)
sp.loader.exec_module(mp)

class MarginPilotTests(unittest.TestCase):
    def test_website_files(self):
        for name in ("index.html","styles.css","app.js","privacy.html","data/site.json","data/articles.json"):
            self.assertTrue((ROOT/name).is_file(),name)
    def test_owner_control(self):
        site=json.loads((ROOT/"data/site.json").read_text())
        self.assertEqual(site["checkout_url"],"")
        self.assertEqual(site["owner_controls"]["monthly_software_budget_usd"],0)
        self.assertFalse(site["owner_controls"]["allow_auto_spending"])
        self.assertFalse(site["owner_controls"]["allow_price_changes"])
    def test_guides(self):
        a=json.loads((ROOT/"data/articles.json").read_text())
        self.assertGreaterEqual(len(a),3)
        self.assertEqual(len({x["slug"] for x in a}),len(a))
    def test_business_math(self):
        self.assertEqual(60/(1-.4),100)
        self.assertEqual(math.ceil(1600/(250-90)),10)
        self.assertEqual((4000+1200)*12/(25*48),52)
    def test_agent_rejects_bad_article(self):
        d={"slug":"some-guide","title":"Why a careful quote process may help owners",
           "description":"Build a simple pricing model with all the essential cost categories.",
           "sections":[{"heading":"Set your prices carefully",
                        "body":"Include labor and supplies and overhead in every quote. "*5}]*3}
        self.assertTrue(mp.valid_article(d,[]))
        self.assertFalse(mp.valid_article(d,[{"slug":"some-guide"}]))
        d["sections"][0]["body"]+="<script>alert('hi')</script>"
        self.assertFalse(mp.valid_article(d,[]))
if __name__=="__main__":unittest.main()
