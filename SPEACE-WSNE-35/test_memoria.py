import unittest
import numpy as np
from analisi import audit,read,measure,contrast
from dati import dataset,SEEDS,GROUPS,order


class Checks(unittest.TestCase):
    def test_isolation(self):
        for seed in SEEDS:
            x,y,k,t,n = dataset(seed)
            train = dataset(seed,True)[0]
            self.assertFalse(np.array_equal(x,train[:len(x)]))
            np.testing.assert_array_equal(x,dataset(seed)[0])
            self.assertEqual(list(np.bincount(k)),[512,256,256])
            np.testing.assert_array_equal(y,(np.arange(37)>=t[:,None])&(k[:,None]==0))
            self.assertTrue(((18<=t)&(t<=26)).all())
            self.assertTrue((x[:,:2]==x[:,3:5]).all())
            self.assertEqual(set(order(seed)),set(GROUPS))

    def test_no_return(self):
        _,y,k,t,_ = dataset(3801)
        p = y[:,15:].astype(float)
        m = measure(p,p.astype(bool),k,t)
        self.assertEqual((m["brier"],m["false"],m["latency"],m["detected"]),(0,0,0,1))
        m = measure(p*0,p.astype(bool),k,t)
        self.assertEqual(m["detected"],0)
        self.assertEqual(m["penalized"],(37-t[k==0]).mean())

    def test_threshold(self):
        _,y,k,t,_ = dataset(3801)
        m = measure(np.full((1024,22),.8),y[:,15:],k,t)
        self.assertEqual((m["early"],m["false"]),(1,1))

    def test_signs(self):
        self.assertEqual(contrast([0]*10,[1]*10)["p"],2/1024)
        self.assertEqual(contrast([1]*10,[1]*10)["p"],1.)

    def test_corruption(self):
        for field in ("drift","start","p","order","loss","range"):
            with self.subTest(field=field):
                d = read(3801)
                r = d["results"][GROUPS[0]]
                if field=="drift":
                    r[field] = .2
                elif field=="start":
                    r[field] = r["end"]
                elif field=="p":
                    r[field][0][0] = .4
                elif field=="order":
                    d["results"] = dict(reversed(list(d["results"].items())))
                elif field=="loss":
                    d["train"]["loss"][1] = -1
                else:
                    d["results"][GROUPS[2]]["p"][1][1] = 2.
                with self.assertRaises(AssertionError):
                    audit(d,3801)


if __name__=="__main__":
    unittest.main()
