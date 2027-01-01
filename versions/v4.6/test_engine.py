import tempfile,unittest,json,copy,subprocess
from pathlib import Path
from project import *
from render import checkpoint
from quality import inspect_cues
from batch import sealed
class Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory()
    self.addCleanup(self.tmp.cleanup)
    self.d=Path(self.tmp.name)
    self.s=[]
    for i in range(80):
        k,items='steps',['First','Second','Third']
        if i%8==7:k='quiz'
        self.s.append(dict(kind=k,title='Headline '+str(i),items=items,take='Check it',
                       en=('Follow the shelf down the central aisle. ' * 4)+'Read the name on the parcel '+str(i)+'.',
                       fr=('Suivez le parcours dans la pièce bleue. '*4)+'Regardez le nom sur la fiche '+str(i)+'.'))
    for i,k in enumerate(['detective','terminal','code','bars','compare']):
        self.s[i]['kind']=k
        self.s[i]['items']={'detective':['Hold'],'bars':['a | 1','b | 0'],'compare':['a | ok','b | ok']}.get(k,self.s[i]['items'])
    self.c=dict(chapters=[[i,'Lab','Labo'] for i in range(1,81,8)],quiz={str(i):[0,2,2] for i in range(8,81,8)})
 def test_engine(self):self.assertTrue(lock_engine())
 def test_valid(self):self.assertTrue(validate_story(self.c,self.s))
 def test_changed(self):
    p=self.d/'01.mp4';p.write_bytes(b'checked')
    save(p.with_suffix('.json'),dict(version='a',frames=4,sha256=sha(p)))
    self.assertTrue(checkpoint(p,'a',4))
    for k,n in [('b',4),('a',3)]:
        with self.assertRaises(AssertionError):checkpoint(p,k,n)
    p.write_bytes(b'changed')
    with self.assertRaises(AssertionError):checkpoint(p,'a',4)
 def test_immutable(self):
    p=self.d/'input.json';exactly(p,b'X');exactly(p,b'X')
    with self.assertRaises(ValueError):exactly(p,b'Y')
 def test_caption(self):
    for text in ['English','Bonjour']:
        cue='1\n00:00:00,000 --> 00:00:01,000\n'+text
        self.assertTrue(inspect_cues(cue,'test',[{'test':text}],[{'begin':0,'end':1}]))
        with self.assertRaises(ValueError):inspect_cues(cue,'test',[{'test':'different'}],[{'begin':0,'end':1}])
 def test_changed_quiz(self):
    self.c['quiz']['8'][1]=100
    with self.assertRaises(ValueError):validate_story(self.c,self.s)
 def test_dup(self):
    self.s[8]['fr']=self.s[0]['fr']
    with self.assertRaises(ValueError):validate_story(self.c,self.s)
 def test_changed_chapter(self):
    self.c['chapters'][4][0]+=1
    with self.assertRaises(ValueError):validate_story(self.c,self.s)
 def test_path(self):
    with self.assertRaises(ValueError):verify_tree(self.d,{'../unsafe':'x'})
 def test_bad_release(self):
    save(self.d/'seal.json',dict(version='a',files={'other':'test'}))
    with self.assertRaises(ValueError):sealed(self.d,'b')
 def test_gateway(self):
    _,_,e=prepare('01')
    self.assertEqual(e['measurements']['gateway']['paths'],['/cart','/cart'])
    self.assertEqual(e['measurements']['calls'],4)
 def test_opening(self):
    r=read(R/'projects/01/lesson.json')
    self.assertNotIn('redémarrer le serveur',r[0]['fr'])
    self.assertIn('redémarrer l’application',r[0]['fr'])
class Listening(unittest.TestCase):
 def test_breaths(self):
    from align import breaths
    g=breaths([('Is it working?',1),('One.',1),('This helps.',1),('End.',1)],.41,0)
    self.assertGreater(g[0],g[1]);self.assertAlmostEqual(sum(g),1.23,5)
 def test_timing(self):
    from align import soften
    import numpy as np
    y=np.zeros(12671,dtype='<i2');y[4299]=17000
    z=soften(y,'fr');self.assertEqual(len(y),len(z));self.assertEqual(np.argmax(abs(z)),4299)
 def test_sibilance(self):
    import numpy as np
    from align import soften
    for f,lo,hi in [(6000,.59,.78),(230,.99,1.01)]:
        x=(7000*np.sin(2*np.pi*np.arange(24000)*f/24000)).astype('<i2')
        self.assertTrue(lo<soften(x,'fr').std()/x.std()<hi)
 def test_names(self):
    from voice import spoken
    self.assertEqual(spoken('Kubernetes TCP','en'),'Kubernetes TCP')
    self.assertIn('carte',spoken('le mot cart dans','fr'))
    self.assertIn(',',spoken('huit mille quatre-vingts au port suivant','fr'))
if __name__=='__main__':unittest.main()

