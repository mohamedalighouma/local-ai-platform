"""Private temporary test data. Synthetic tones and flags here never approve real material."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import subprocess
import shutil
import intake as t


def save(p, doc):
    p.write_text(json.dumps(doc), encoding='utf-8')


class Fixture:
    def setUp(self):
        stack = tempfile.TemporaryDirectory()
        self.addCleanup(stack.cleanup)
        self.top = Path(stack.name)
        self.reg = self.top/'registry'
        self.reg.mkdir()
        self.snap = {'channel': t.CHANNEL, 'reviewed': True, 'rows': []}
        save(self.reg/'reserved.json', self.snap)
        self.new('ai-week-05')

    def new(self, slot):
        self.slot = slot
        self.f = self.top/slot
        self.f.mkdir()
        self.meta = dict(slot=slot, title='Synthetic demonstration title', en_original=slot, fr_original=None)
        save(self.f/'episode.json', self.meta)
        for k in t.REQUIRED:
            (self.f/k).write_bytes((k+' fictional data for '+slot).encode())

    def call(self, cmd='check'):
        return t.perform(cmd, self.slot, self.f, self.reg)

    def simulate(self):
        self.review = self.call('fingerprint')
        self.review.update(reviewer='TEST ONLY', note='Temporary fixture for testing only.',
                           **{key: True for key in t.CONFIRM})
        save(self.f/'review.json', self.review)

    def stop(self):
        with self.assertRaises((t.Hold, OSError)):
            self.call('record')


class Offline(Fixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        mock = patch.object(t, 'probe', return_value=2.0)
        mock.start()
        self.addCleanup(mock.stop)

    def test_allowed(self):
        self.assertEqual(len(t.SLOTS), 420)
        self.assertTrue({'ai-week-05','ai-week-52','byte-01','byte-07'} <= t.SLOTS)
        self.assertTrue({'class-2027-01-01','class-2027-12-31'} <= t.SLOTS)
        for key in ['class-2027-02-29','class-2026-12-31','class-2028-01-01','byte-08','ai-week-04','ai-week-53','short-2027-01-03','../byte-01']:
            with self.assertRaises(t.Hold):
                t.perform('fingerprint', key, self.f)

    def test_invalid_title_or_slot(self):
        for key, val in [('title',''),('title','x'*101),('title','<unsafe>'),('fr_original','byte-01'),('en_original','byte-01')]:
            save(self.f/'episode.json',{**self.meta,key:val})
            with self.assertRaises(t.Hold):
                self.call('fingerprint')

    def test_missing_stale_and_unapproved(self):
        self.stop()
        r = self.call('fingerprint')
        save(self.f/'review.json', r)
        self.stop()
        self.simulate()
        for k in t.REQUIRED:
            p = self.f/k
            old = p.read_bytes()
            p.unlink()
            self.stop()
            p.write_bytes(old+b' altered')
            self.stop()
            p.write_bytes(old)
        self.assertEqual(len(list(self.reg.iterdir())),1)

    def test_readonly_and_idempotent(self):
        self.simulate()
        self.call()
        self.assertEqual(len(list(self.reg.iterdir())),1)
        self.call('record')
        p = self.reg/(self.slot+'.receipt.json')
        previous = p.read_bytes()
        self.assertEqual(self.call('record')['status'], 'existing receipt verified')
        (self.f/'script.txt').write_text('A different script entirely')
        self.simulate()
        self.stop()
        self.assertEqual(previous,p.read_bytes())
        p.write_text('{}')
        with self.assertRaises(KeyError):
            self.call('record')

    def test_duplicate_script_movie_and_demo(self):
        self.simulate()
        self.call('record')
        src = self.f
        for n,k in enumerate(['script.txt','demo-input.txt','en.mp4'],1):
            self.new('byte-0'+str(n))
            raw = (src/k).read_bytes()
            (self.f/k).write_bytes(raw if k=='en.mp4' else b'  '+raw.upper()+b'\n')
            self.simulate()
            self.stop()
        self.new('byte-07')
        self.simulate()
        self.call('record')

    def test_reserved_and_unknown(self):
        self.simulate()
        self.snap['rows'] = [self.review['reserved_key']]
        save(self.reg/'reserved.json',self.snap)
        self.stop()
        for k in ['master','demo','script']:
            self.snap['rows']=[{i: ('byte-04' if i=='slot' else v if i==k else 'e'*64)
                                for i,v in self.review['reserved_key'].items()}]
            save(self.reg/'reserved.json',self.snap)
            self.stop()
        self.snap['reviewed']=False
        save(self.reg/'reserved.json',self.snap)
        self.stop()
        (self.reg/'reserved.json').unlink()
        self.stop()

    def test_concurrent(self):
        self.simulate()
        (self.reg/'.intake-lock').mkdir()
        self.stop()
        self.assertTrue((self.reg/'.intake-lock').is_dir())


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Install both media tools for decode tests')
class AudioVideo(Fixture, unittest.TestCase):
    def make(self, *args):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1',*map(str,args)],
                       check=True, timeout=30)

    def test_real_decode_then_failure(self):
        self.make('-f','lavfi','-i','color=blue:s=1280x720:r=5:d=1',
                  '-f','lavfi','-i','sine=frequency=480:sample_rate=48000:duration=1',
                  '-metadata:s:a:0','language=eng','-c:v','libx264','-preset','ultrafast','-threads','1',
                  '-pix_fmt','yuv420p','-c:a','aac',self.f/'en.mp4')
        save(self.f/'episode.json', {**self.meta,'fr_original':self.slot})
        for d,c,signal in [('1',1,'440'),('1.4',2,'440'),('1',2,'0'),('1',2,'660')]:
            self.make('-f','lavfi','-i',f'sine=frequency={signal}:sample_rate=48000:duration={d}',
                      '-ac',c,'-c:a','pcm_s16le',self.f/'fr.wav')
            self.simulate()
            if signal!='660':
                self.stop()
            else:
                self.assertEqual(self.call()['seconds'],1.0)
        (self.f/'en.mp4').write_bytes(b'Broken movie')
        self.simulate()
        self.stop()


if __name__ == '__main__':
    unittest.main()
