import unittest
import numpy as np
from analisi import audit,read,measure,contrast
from dati import dataset,SEEDS,GROUPS,order,checks,sparse,risks,update,SIZES,tune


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
            self.assertEqual(set(order(seed,0)),set(GROUPS))

    def test_no_return(self):
        _,y,k,t,_ = dataset(4201)
        p = y[:,15:].astype(float)
        m = measure(p,p.astype(bool),k,t)
        self.assertEqual((m["brier"],m["false"],m["latency"],m["detected"]),(0,0,0,1))
        m = measure(p*0,p.astype(bool),k,t)
        self.assertEqual(m["detected"],0)
        self.assertEqual(m["penalized"],(37-t[k==0]).mean())

    def test_threshold(self):
        _,y,k,t,_ = dataset(4201)
        m = measure(np.full((1024,22),.8),y[:,15:],k,t)
        self.assertEqual((m["early"],m["false"]),(1,1))

    def test_signs(self):
        self.assertEqual(contrast([0]*10,[1]*10)["p"],2/1024)
        self.assertEqual(contrast([1]*10,[1]*10)["p"],1.)

    def test_sparse(self):
        e = np.array([[.9,.9,.9,.3],[.9,.9,.9,.9]])
        r = np.array([[.15,.16,.75,1],[0,.8,.9,1]])
        first,mask,p = sparse(e,r,(.15,.75))
        np.testing.assert_array_equal(first,[17,0])
        self.assertEqual(mask.sum(),1)
        np.testing.assert_allclose(p,[[.9,.9,.25,.3],[.9,.2,.1,0]])

    def test_state(self):
        x = dataset(4201)[0][:2]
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

    def test_memory(self):
        for g in range(5):
            self.assertEqual(update(g,2,4,2),None if g<2 else 2)
        self.assertEqual(update(2,2,8,2),2)
        self.assertEqual(update(3,2,8,2),3)
        self.assertIsNone(update(4,2,8,2))
        self.assertIsNone(update(4,2,1,2))
        self.assertEqual(update(4,2,5,2),2)
        for g in (2,3,4):
            self.assertEqual(update(g,2,.1,0),2)

    def test_prefix(self):
        d = read(4201)
        v = np.array(d["risk"]["weights"])
        for i,ep in enumerate(d["episodes"]):
            x = dataset(4201,i+3)[0]
            p = np.array(ep["ref"][0],np.float32)
            for c in (19,25,31):
                xp,pp = x[:,:c],p[:,:c]
                r = risks(xp,pp,v)
                for name,row in ep["results"].items():
                    pair = row["pair"]
                    mask = checks(xp,pp,v)[1] if pair is None else sparse(pp[:,15:],r,pair)[1]
                    np.testing.assert_array_equal(mask,np.array(row["mask"])[:,:c-15])

    def test_ledger(self):
        d = read(4201)
        _,rows = audit(d,4201)
        for g in GROUPS:
            seq = [r for r in rows if r["group"]==g]
            self.assertEqual([r["size"] for r in seq],list(SIZES))
            n = sum(r["request"] for r in seq)
            if g!=GROUPS[4]:
                self.assertEqual(n,[0,6,1,1][GROUPS.index(g)])
            self.assertAlmostEqual(seq[-1]["cumulative"],sum(r["profile_j"]+r["selection_j"]+r["eval_j"] for r in seq))
            for r in seq:
                self.assertTrue(r["calls"]<=r["physical"]<=2*r["calls"])

    def test_replay(self):
        d = read(4201)
        cx,cy = dataset(4201,2)[:2]
        cp,q = [np.array(a,np.float32) for a in d["cal"]]
        v = np.array(d["risk"]["weights"])
        for ep in d["episodes"]:
            row = ep["results"][GROUPS[4]]
            pair,grid = tune(cx,cp,q,cy,v,row["price"])
            self.assertEqual(len(grid),25)
            self.assertEqual(list(pair),row["pair"])
            for z in grid:
                self.assertAlmostEqual(z["score"],z["false"]+z["miss"]+z["brier"]+.02*z["calls"]*row["price"])

    def test_corruption(self):
        d = read(4201)
        ep = d["episodes"][0]
        r = ep["results"][GROUPS[4]]
        for obj,key in [(ep,"size"),(r,"calls"),(r,"price"),(r["pair"],0),
                        (r["p"][0],0),(r["mask"][0],0),(d["risk"]["weights"],0)]:
            old = obj[key]
            obj[key] = (not old) if isinstance(old,bool) else old+1
            with self.assertRaises(AssertionError):
                audit(d,4201)
            obj[key] = old


if __name__=="__main__":
    unittest.main()
