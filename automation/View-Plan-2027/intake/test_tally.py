from unittest.mock import patch
import unittest
from test_intake import Fixture,save
from intake import read,Hold
from tally import report

class TestTally(Fixture,unittest.TestCase):
    def test_isolation(self):
        self.assertEqual(report(self.reg,'new')['classes'],[])
        with patch('intake.probe',return_value=3421.059):
            self.simulate()
            self.call('record')
            self.assertEqual(report(self.reg,'new')['classes'],[])
            self.new('class-2027-01-03')
            self.simulate()
            self.call('record')
            self.call('record')
        self.assertEqual([x['milliseconds'] for x in report(self.reg,'new')['classes']],[3421059])
        with self.assertRaises(Hold):report(self.reg,'invalid')
        mutex=self.reg/'.intake-lock'
        mutex.mkdir()
        with self.assertRaises(Hold):report(self.reg,'ai')
        mutex.rmdir()
        p=self.reg/(self.slot+'.receipt.json')
        doc=read(p)
        doc['entry']['seconds']+=1
        save(p,doc)
        with self.assertRaises(Hold):report(self.reg,'new')
