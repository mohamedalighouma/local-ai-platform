"""Offline geometry, motion, and compatibility tests. Run in the studio root."""
import unittest
from PIL import ImageChops
from animate import Scene
from motifs import MotionScene

DEMO = {
    'route': ('Where does the request go?', ['Client | GET /color','Service | port 80','Backend | 8081 REFUSED']),
    'timeline': ('What did the trace establish?', ['00:01 | The app listens on 8080','00:03 | Port 8081 refuses the connection','00:06 | The direct request to 8080 returns coral']),
    'terminal': ('Watch the local test', ['$ python demo.py','APP 127.0.0.1:8080','80 -> 8081  REFUSED','80 -> 8080  HTTP 200  coral','NO LISTENER EVIDENCE  HOLD']),
    'trace': ('Trace the setting', ['Client | GET','Service | 80','Target | 8080']),
}
CONFIG = {'duration':20,'creator':'Mohamed Ali Ghouma','chapters':[[1,'Port mapping','Ports']]}
TIMES = [{'begin':0,'end':20,'en':[[.3,1.9],[2.5,9],[10.5,18.3]],'fr':[[.2,6],[8,17]]}]


def build(kind,items=None,cls=MotionScene):
    title,values=DEMO[kind]
    rows=[dict(kind=kind,title=title,items=values if items is None else items,
               take='Check the listener alongside the route.')]
    return cls(0,CONFIG,rows,TIMES)


class MotifTests(unittest.TestCase):
    def test_motion_and_replay(self):
        for kind in ('route','timeline','terminal'):
            with self.subTest(kind=kind):
                s=build(kind)
                # Compare only the instructional area. Header and progress never count.
                center=(80,264,1840,823)
                first=s.frame(1.0).crop(center)
                mid=s.frame(9.0).crop(center)
                end=s.frame(19.9).crop(center)
                for a,b in [(first,mid),(mid,end)]:
                    diff=ImageChops.difference(a,b)
                    self.assertIsNotNone(diff.getbbox())
                    self.assertGreater(sum(diff.convert('L').histogram()[32:]),1800)
                self.assertIsNone(ImageChops.difference(mid,s.frame(9.0).crop(center)).getbbox())

    def test_geometry_and_width_limits(self):
        for kind,values in [('route',['W'*20+' | '+'W'*24]*3),
                            ('timeline',['W'*16+' | '+'W'*56]*3),
                            ('terminal',['W'*60]*6)]:
            s=build(kind,values)
            for t in (0,10,19.999):
                frame=s.frame(t)
                self.assertEqual(frame.mode,'RGB')
                self.assertEqual(frame.size,(1920,1080))
            for layer in s.layers:
                left,top,right,bottom=layer.getbbox()
                self.assertLess(right,layer.width)
                self.assertLess(bottom,layer.height)

    def test_unusable_layout_fails(self):
        for kind,items in [('route',['Client | Hello']*2),('route',['no separator']*3),
                           ('timeline',['time | '+'x'*57]*3),('terminal',['abc']*7),
                           ('terminal',['q'*61]*3)]:
            with self.assertRaises(ValueError):build(kind,items)

    def test_v3_unchanged(self):
        legacy=build('trace',cls=Scene)
        v4=build('trace')
        for t in (0,2.0,12.0,19.99):
            self.assertIsNone(ImageChops.difference(legacy.frame(t),v4.frame(t)).getbbox())


if __name__=='__main__':unittest.main()
