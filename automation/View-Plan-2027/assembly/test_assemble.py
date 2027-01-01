from pathlib import Path
import subprocess as sp
import tempfile,unittest,shutil
import assemble as a

class Cases(unittest.TestCase):
    def setUp(self):
        top=tempfile.TemporaryDirectory(dir='.')
        self.addCleanup(top.cleanup)
        self.root=Path(top.name)
        self.output=self.root/'episode'
        self.sheet=self.root/'order.csv'
        self.sheet.write_text('blue.mp4,The clue\nred.mp4,The fix\n')
        for c,hz in [('blue',420),('red',540)]:
            sp.run(['ffmpeg','-nostdin','-loglevel','error','-f','lavfi','-i',f'color=c={c}:size=1280x720:rate=25:duration=1.2',
              '-f','lavfi','-i',f'sine=f={hz}:sample_rate=48000:duration=1.2','-threads','1','-c:v','libx264','-preset','veryfast','-crf','20',
              '-c:a','aac','-ac','2','-metadata:s:a:0','language=eng',str(self.root/f'{c}.mp4')],check=True)
    def test_roundtrip(self):
        r=a.assemble(self.sheet,self.output)
        self.assertEqual(r['seconds'],2.4)
        self.assertEqual(r['frames'],60)
        self.assertEqual((self.output/'chapters.txt').read_text(),'00:00:00 The clue\n00:00:01 The fix\n')
        with self.assertRaises(ValueError):a.assemble(self.sheet,self.output)
    def test_duplicates(self):
        shutil.copyfile(self.root/'blue.mp4',self.root/'red.mp4')
        with self.assertRaisesRegex(ValueError,'Repeated'):a.assemble(self.sheet,self.output)
        self.assertFalse(self.output.exists())
    def test_bad_path(self):
        self.sheet.write_text('../bad.mp4,Wrong\nred.mp4,No\n')
        with self.assertRaises(ValueError):a.assemble(self.sheet,self.output)
    def test_bad_input(self):
        (self.root/'blue.mp4').write_bytes(b'broken')
        with self.assertRaises(ValueError):a.assemble(self.sheet,self.output)

if __name__=='__main__':unittest.main()
