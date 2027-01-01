from pathlib import Path
import tempfile,unittest,copy,json
import test_demo,test_motifs,demo
from evidence import compile_case,expected
from runner import preflight,verify_files,sha
from adaptive import FrameWriter
from motifs import MotionScene
from quality import inspect_cues
from voice import spoken
from check import validate
class Studio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(__file__).with_name('case.json').read_bytes()
        cls.proof=demo.run()
        cls.c,cls.s,cls.e=compile_case(cls.raw,cls.proof)
        cls.t=[{'begin':21*i,'end':21*i+21,'type':r['kind'],'en':[[.25,4],[5,11],[14,20]]} for i,r in enumerate(cls.s)]
    def test_bad_evidence(self):
        for k,v in [('listener',8091),('service_port',81),('served_paths',[]),('lines',['stale'])]:
            with self.assertRaises(ValueError):expected(dict(self.proof,**{k:v}))
        for i,k,v in [(2,'attempted',True),(0,'target',8080),(1,'result','timeout')]:
            t=copy.deepcopy(self.proof);t['cases'][i][k]=v
            with self.assertRaises(ValueError):expected(t)
    def test_lesson_pin(self):
        for a,b in [(b'8081',b'8089'),(b'{{wrong}}',b'{{good}}'),(b'kubernetes.io',b'example.org'),(b'Docker',b'Cloud'),(b'80 ',b'99 ')]:
            if a in self.raw:
                with self.assertRaises(ValueError):compile_case(self.raw.replace(a,b),self.proof)
    def test_duplicates(self):
        rows=copy.deepcopy(self.s);rows[-1]['fr']=rows[0]['fr']
        with self.assertRaises(ValueError):validate(rows)
    def test_performance_equivalence(self):
        for j in (2,6,8):
            sc=MotionScene(j,self.c,self.s,self.t);ad=FrameWriter(sc);sampled=0
            for i in [*range(53,61),*range(109,115),*range(192,202),*range(229,236)]:
                t=i/12;blocks=ad.segments(t)
                if len(blocks)>1:
                    sampled+=1;self.assertEqual(b''.join(blocks),sc.frame(t).tobytes())
            self.assertGreater(sampled,0)
    def test_visual(self):
        for j in range(len(self.s)):
            sc=MotionScene(j,self.c,self.s,self.t)
            x=sc.frame(3.2);y=sc.frame(19.2)
            self.assertEqual(x.size,(1920,1080));self.assertNotEqual(x.resize((32,18)).tobytes(),y.resize((32,18)).tobytes())
    def test_technical_speech(self):
        self.assertEqual(spoken('8081','fr'),'huit mille quatre-vingt-un')
        self.assertEqual(spoken('8080','en'),'eighty eighty')
        self.assertEqual(spoken('80','fr'),'quatre-vingts')
    def test_caption(self):
        sub='1\n00:00:00,100 --> 00:00:01,000\nHello'
        inspect_cues(sub,'en',[{'en':'Hello'}],self.t[:1])
        for bad in [sub.replace('Hello','Bonjour'),sub.replace('01,000','21,420'),sub.replace('01,000','00,101')]:
            with self.assertRaises(ValueError):inspect_cues(bad,'en',[{'en':'Hello'}],self.t[:1])
    def test_disk(self):
        with self.assertRaises(ValueError):preflight(11999999999)
        preflight(12000000000)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'film';p.write_bytes(b'correct');lock={'film':sha(p)}
            verify_files(p.parent,lock);p.write_bytes(b'wrong')
            with self.assertRaises(ValueError):verify_files(p.parent,lock)
            with self.assertRaises(ValueError):verify_files(p.parent,{'../film':sha(p)})
if __name__=='__main__':
    runner=unittest.TextTestRunner()
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(m) for m in (test_demo,test_motifs,__import__('__main__'))])
    result=runner.run(suite)
    if not result.wasSuccessful() or result.testsRun!=21:raise SystemExit(1)
