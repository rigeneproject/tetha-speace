import unittest
import numpy as np
from analisi import audit,read,measure,contrast,decisions
from dati import dataset,SEEDS,GROUPS,order,select,checks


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
        _,y,k,t,_ = dataset(4001)
        p = y[:,15:].astype(float)
        m = measure(p,p.astype(bool),k,t)
        self.assertEqual((m["brier"],m["false"],m["latency"],m["detected"]),(0,0,0,1))
        m = measure(p*0,p.astype(bool),k,t)
        self.assertEqual(m["detected"],0)
        self.assertEqual(m["penalized"],(37-t[k==0]).mean())

    def test_threshold(self):
        _,y,k,t,_ = dataset(4001)
        m = measure(np.full((1024,22),.8),y[:,15:],k,t)
        self.assertEqual((m["early"],m["false"]),(1,1))

    def test_signs(self):
        self.assertEqual(contrast([0]*10,[1]*10)["p"],2/1024)
        self.assertEqual(contrast([1]*10,[1]*10)["p"],1.)

    def test_prefix(self):
        d = read(4001)
        x = dataset(4001)[0]
        p = np.pad(np.array(d["results"][GROUPS[0]]["p"]),((0,0),(15,0)))
        v = np.array(d["risk"]["weights"])
        w = np.array(d["cal"]["weights"])
        for c in (19,25,31):
            full = select(x,p,w)[0]
            first = select(x[:,:c],p[:,:c],w)[0]
            np.testing.assert_array_equal(first,np.where(full<=c,full,0))
            for weights in (v,None):
                full,mask = checks(x,p,weights)
                first,partial = checks(x[:,:c],p[:,:c],weights)
                np.testing.assert_array_equal(first,np.where(full<=c,full,0))
                np.testing.assert_array_equal(partial,mask[:,:c-15])

    def test_state(self):
        x = dataset(4001)[0][:2]
        p = np.zeros_like(x,float)
        p[:,16] = .8
        p[0,15] = .9
        w = np.zeros(66)
        w[0],w[1] = -1.55,2
        # r=0,25 poi 0,05. La seconda riga resta inattiva.
        first,mask = checks(x,p,w)
        np.testing.assert_array_equal(first,[16,0])
        np.testing.assert_array_equal(mask[:,:2],[[True,True],[False,False]])
        self.assertFalse(checks(x,p,np.zeros(66))[1].any())
        self.assertEqual(checks(x,p,None)[1].sum(),3)

    def test_accounting(self):
        d = read(4001)
        _,rows,_ = audit(d,4001)
        actions = list(decisions(d,4001))
        for r in rows:
            if r["group"] not in GROUPS[3:]:
                continue
            group = [a for a in actions if a["group"]==r["group"]]
            self.assertEqual(sum(a["checked"] for a in group),r["used_outputs"])
            self.assertEqual(sum(a["proposals"] for a in group),r["proposals"])
            for i,key in enumerate(("rejected_false","rejected_true")):
                self.assertEqual(sum(a["veto"] for a in group if a["target"]==i),r[key])
            self.assertTrue(all(a["veto"]<=a["checked"]<=a["proposals"] for a in group))

    def test_routes(self):
        for key in ("weights","reps","first","calls","scores"):
            d = read(4001)
            r = d["results"][GROUPS[4]]
            if key=="weights":
                d["risk"][key][0] += 1
            elif key=="first":
                r[key][0] += 1
            elif key=="scores":
                r[key][0][0] += 1
            else:
                r[key] += 1
            with self.assertRaises(AssertionError):
                audit(d,4001)

    def test_corruption(self):
        for field in ("drift","start","p","order","loss","range"):
            with self.subTest(field=field):
                d = read(4001)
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
                    audit(d,4001)


if __name__=="__main__":
    unittest.main()
