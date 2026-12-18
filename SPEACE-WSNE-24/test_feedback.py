"""Esiti differiti, censura ed equivalenza tra implementazione e ricostruzione."""
import unittest
import numpy as np
from politica import Delayed
from verifica24 import Audit


class FeedbackTest(unittest.TestCase):
    def test_calendar(self):
        for group in ("DELAY","HIST","META"):
            with self.subTest(group=group):
                online = Delayed(group)
                audit = Audit(1,"STR",group)
                rows = []
                for c in (3,4,5,9,10,12,15,16):
                    for k in (3,4):
                        row = dict(scores=[.004*(1+c%6)],age=3,hazard=.3,c=c,k=k)
                        allowed = c!=12
                        x = online.visit(k,c,row,allowed,[.1,.2,.7],.52,.56)
                        self.assertEqual(x,audit.step(row,allowed,.7,.52,.56))
                        rows.append(row)
                        if c in (4,5,10,16):
                            self.assertNotIn("decision",row)
                            self.assertNotIn("feedback",row)
                        if c==9:
                            self.assertEqual(row["feedback"][0],3)
                        if c==12:
                            self.assertEqual(row["feedback"][0],9)
                            self.assertNotIn("decision",row)
                log = audit.finish(dict(pending=sorted(online.pending),rows=rows))
                self.assertEqual(len(log),6)
                self.assertEqual(sum(a[5]=="" for a in log),2)
                self.assertTrue(all(a[5]=="" or a[5]-a[4]>=3 for a in log))

    def test_no_update_before_due(self):
        m = Delayed("META")
        for c in (4,5,6):
            row = dict(scores=[.04],age=3,hazard=.25)
            m.visit(4,c,row,True,[.2,.3,.5],.4,.55)
            np.testing.assert_array_equal(m.b,0)
        row = dict(scores=[.005],age=3,hazard=.25)
        m.visit(4,7,row,True,[.2,.3,.5],.4,.55)
        self.assertAlmostEqual(row["feedback"][-1],.7)
        self.assertGreater(np.linalg.norm(m.b),0)


if __name__=="__main__":
    unittest.main()
