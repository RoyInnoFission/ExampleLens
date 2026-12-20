import unittest
from records import run,enc
from polygons import valid,check_mesh,square
from segment12 import lengths,segmenter
from base12 import *
class Segment(unittest.TestCase):
    def test_unicode(self):
        self.assertEqual(lengths(''),'')
        self.assertEqual(lengths('\r\n'),'2')
        self.assertEqual(lengths('\U0001f1ee\U0001f1f3\U0001f1ef'),'2,1')
        self.assertEqual(lengths('Hi!\n🇮🇳\nOK'),'1,1,1,1,2,1,1,1')
    def test_drift(self):
        self.assertEqual(lengths('✁\u200d✁','16.0.0'),'3')
        self.assertEqual(lengths('✁\u200d✁','17.0.0'),'2,1')
    def test_gb9c(self):
        self.assertEqual(lengths('\u094d\u0915','18.0.0'),'2')
        self.assertEqual(lengths('\u094d\u0915','17.0.0'),'1,1')
    def test_invalid(self):
        with self.assertRaises(ValueError):lengths('\udc00')
        with self.assertRaises(ValueError):segmenter('unknown')
class Polygons(unittest.TestCase):
    def test_shape(self):
        poly=[square(0,0,10)]
        self.assertTrue(valid(poly));self.assertEqual(check_mesh(poly,[0,1,2,0,3,2]),'200')
        self.assertEqual(check_mesh(poly,[0,1,4]),'invalid')
    def test_bad(self):
        self.assertFalse(valid([[[0,0],[2,2],[2,0],[0,2]]]))
        self.assertFalse(valid([square(0,0,10),square(0,0,1)]))
        self.assertFalse(valid([square(0,0,10),square(2,2,6),square(3,3,2)]))
        self.assertTrue(valid([square(0,0,10),square(2,2,4)]))
class Documents(unittest.TestCase):
    def test_pointer(self):
        self.assertEqual(run({'x/y':0},[dict(op='replace',path='/x~1y',value=2)]),{'x/y':2})
        self.assertEqual(run({'~1':0},[dict(op='remove',path='/~01')]),{})
    def test_number(self):
        with self.assertRaises(ValueError):run([True],[dict(op='test',path='/0',value=1)])
        self.assertNotEqual(enc({'a':1}),enc({'a':True}))
    def test_moves(self):
        self.assertEqual(run(['a','b','c'],[{'op':'move','from':'/0','path':'/2'}]),['b','c','a'])
        self.assertEqual(run({},[dict(op='add',path='',value=[1])]),[1])
    def test_copy(self):
        r=run({'a':[]},[{'op':'copy','from':'/a','path':'/b'},dict(op='add',path='/b/-',value=1)])
        self.assertEqual(r,{'a':[],'b':[1]})
    def test_invalid(self):
        with self.assertRaises(IndexError):run([2],[dict(op='replace',path='/1',value=3)])
        with self.assertRaises(KeyError):run({},[dict(op='remove',path='/a')])
        with self.assertRaises(ValueError):run([2],[dict(op='remove',path='/00')])
class Evidence(unittest.TestCase):
    def test_rosters(self):
        for f,n,executed,states in [('flow.csv',239,224,'state'),('record-flow.csv',155,114,'status')]:
            x=rows(f)
            self.assertEqual(len(set(q['key'] for q in x)),n)
            self.assertEqual(sum(q[states]=='ran' for q in x),executed)
    def test_counts(self):
        s=rows('evidence.csv');self.assertEqual(len(s),18)
        self.assertEqual(len({x['group'] for x in s}),15)
        self.assertEqual(sum(int(r['fixed']) for r in s),936)
        self.assertTrue(all(r['fixed']==r['secondary_agreed']==r['detected'] for r in s))
    def test_disjoint(self):
        from unicode_audit import suite
        known=set(read('prior-emoji.gz')['inputs'])
        for xs in read('prior-inputs.gz').values():known.update(xs)
        self.assertEqual(len(set(k for k,v in suite())-known),87)
    def test_sensitivity(self):
        s=rows('repair-robustness.csv')
        self.assertEqual({k:sum(int(r['robust']) for r in s if r['method']==k) for k in ['exact','pair','first']},dict(exact=936,pair=936,first=862))
if __name__=='__main__':unittest.main()
