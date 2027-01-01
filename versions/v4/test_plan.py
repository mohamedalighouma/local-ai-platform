import tempfile,unittest,sys,csv,json
from pathlib import Path
import planner as p
if __name__=='__main__' and len(sys.argv)>1 and not sys.argv[1].startswith('-'):CAL=Path(sys.argv.pop(1))
else:CAL=p.ROOT/'planning'/'730-Hour-Calendar.csv'
class DraftTests(unittest.TestCase):
    def setUp(self):
        with CAL.open(encoding='utf-8-sig',newline='') as f:self.rows=list(csv.DictReader(f))
        self.topics=json.loads((p.ROOT/'topics.json').read_text(encoding='utf-8'))
        self.answers=json.loads((p.ROOT/'answers.json').read_text(encoding='utf-8'))
    def check_rejected(self):
        with self.assertRaises(ValueError):p.assemble(self.rows,self.topics,self.answers)
    def test_exact(self):
        plan=p.read_plan(CAL)
        p.verify(plan,p.ROOT/'briefs')
        self.assertEqual(len(plan['briefs']),10)
        self.assertTrue(all(b['status']=='draft' and b['added_credit_ms']==0 and not b['renderable'] for b in plan['briefs']))
    def test_wrong_date(self):
        self.rows[175]['date']=self.rows[176]['date'];self.check_rejected()
    def test_wrong_id(self):
        self.rows[-1]['slot']=self.rows[0]['slot'];self.check_rejected()
    def test_overcredit(self):
        self.rows[7]['credit_ms']='8000000';self.check_rejected()
    def test_unrecognized(self):
        self.topics['beats'][0][0]='unverified';self.check_rejected()
    def test_duplicate(self):
        self.topics['beats'][3][3]=self.topics['beats'][5][3];self.check_rejected()
    def test_input_hashes(self):
        with tempfile.TemporaryDirectory() as td:
            paths=[CAL,p.ROOT/'topics.json',p.ROOT/'answers.json']
            for j,path in enumerate(paths):
                copy=Path(td)/path.name
                copy.write_bytes(path.read_bytes()+b' ')
                with self.assertRaises(ValueError):p.read_plan(*(paths[:j]+[copy]+paths[j+1:]))
    def test_overwrite_and_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)/'drafts';plan=p.read_plan(CAL);p.create(plan,d)
            (d/'research.json').write_bytes(b'changed')
            with self.assertRaises(FileExistsError):p.create(plan,d)
            with self.assertRaises(ValueError):p.verify(plan,d)
if __name__=='__main__':unittest.main()
