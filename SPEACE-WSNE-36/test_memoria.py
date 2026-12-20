import unittest
import numpy as np
from analisi import audit,read,measure,contrast,decisions
from dati import dataset,SEEDS,GROUPS,order,select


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
        _,y,k,t,_ = dataset(3901)
        p = y[:,15:].astype(float)
        m = measure(p,p.astype(bool),k,t)
        self.assertEqual((m["brier"],m["false"],m["latency"],m["detected"]),(0,0,0,1))
        m = measure(p*0,p.astype(bool),k,t)
        self.assertEqual(m["detected"],0)
        self.assertEqual(m["penalized"],(37-t[k==0]).mean())

    def test_threshold(self):
        _,y,k,t,_ = dataset(3901)
        m = measure(np.full((1024,22),.8),y[:,15:],k,t)
        self.assertEqual((m["early"],m["false"]),(1,1))

    def test_signs(self):
        self.assertEqual(contrast([0]*10,[1]*10)["p"],2/1024)
        self.assertEqual(contrast([1]*10,[1]*10)["p"],1.)

    def test_prefix(self):
        d = read(3901)
        x = dataset(3901)[0]
        p = np.pad(np.array(d["results"][GROUPS[0]]["p"]),((0,0),(15,0)))
        for g in range(2,5):
            for c in (19,25):
                w = np.array(d["cal"]["weights"])
                full = select(x,p,g,w)[0]
                first = select(x[:,:c],p[:,:c],g,w)[0]
                np.testing.assert_array_equal(first,np.where(full<=c,full,0))

    def test_accounting(self):
        d = read(3901)
        _,rows,_ = audit(d,3901)
        actions = list(decisions(d,3901))
        for r in rows:
            if r["group"] not in GROUPS[2:]:
                continue
            eligible = 1024
            total = 0
            for c in (19,25,31):
                yes,no = [v for v in actions if v["group"]==r["group"] and v["cycle"]==c]
                self.assertEqual(yes["n"]+no["n"],eligible)
                self.assertEqual(yes["n"],r["at"+str(c)])
                eligible = no["n"]
                total += yes["gain_sum"]*(38-c)
            self.assertAlmostEqual(total/(22*1024),r["realized"],places=7)
            self.assertEqual(eligible,1024*(1-r["activation"]))

    def test_routes(self):
        for key in ("weights","reps","first","calls","scores"):
            d = read(3901)
            r = d["results"][GROUPS[4]]
            if key=="weights":
                d["cal"][key][0] += 1
            elif key=="first":
                r[key][0] += 1
            elif key=="scores":
                r[key][0][0] += 1
            else:
                r[key] += 1
            with self.assertRaises(AssertionError):
                audit(d,3901)

    def test_corruption(self):
        for field in ("drift","start","p","order","loss","range"):
            with self.subTest(field=field):
                d = read(3901)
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
                    audit(d,3901)


if __name__=="__main__":
    unittest.main()
