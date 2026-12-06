import unittest
from engine_selector import select

class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.good=dict(id="ltx",role="video",ready=True,real_inference_verified=True,zero_cost_confirmed=True,incremental_cost=0,licensed=True,supports_requested_input=True,quality=.8,speed=.6)
    def test_select(self): self.assertEqual(select([self.good])["selected"],"ltx")
    def test_unknown_cost(self): self.assertIsNone(select([dict(self.good,incremental_cost=None)])["selected"])
    def test_paid(self): self.assertIsNone(select([dict(self.good,incremental_cost=1)])["selected"])
    def test_unverified(self): self.assertIsNone(select([dict(self.good,real_inference_verified=False)])["selected"])
    def test_wrong_role(self): self.assertIsNone(select([dict(self.good,role="editing")])["selected"])
    def test_ranking(self): self.assertEqual(select([self.good,dict(self.good,id="wan",quality=.9)])["selected"],"wan")
    def test_no_submission(self): self.assertFalse(select([self.good])["generation_submitted"])
if __name__=="__main__": unittest.main()
