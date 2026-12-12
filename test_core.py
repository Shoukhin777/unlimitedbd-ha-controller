# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_transition(self):
        self.assertEqual(run(E)["state"]["owner"],"standby")
    def test_epoch(self):
        self.assertEqual(run(E)["state"]["epoch"],2)
    def test_blocked(self):
        d=copy.deepcopy(E);d["snapshots"][-1]["fenced"]=[];self.assertEqual(run(d)["events"][-1]["reason"],"blocked_missing_fencing_evidence")
    def test_qualify(self):
        self.assertIsNone(run(dict(E,snapshots=E["snapshots"][:1]))["state"]["owner"])
    def test_no_failback(self):
        d=copy.deepcopy(E);d["snapshots"] += [dict(at=4,health=dict(primary=True,standby=True),fenced=[]),dict(at=5,health=dict(primary=True,standby=True),fenced=[])];self.assertEqual(run(d)["state"]["owner"],"standby")
    def test_persist(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/"state.sqlite");run(dict(E,snapshots=E["snapshots"][:2]),db);self.assertEqual(run(dict(E,snapshots=E["snapshots"][2:]),db)["state"]["epoch"],2)
    def test_bad_fence(self):
        d=copy.deepcopy(E);d["snapshots"][0]["fenced"]=["primary"];self.assertRaises(ValueError,run,d)
    def test_stale(self):
        d=copy.deepcopy(E);d["snapshots"][1]["at"]=1;self.assertRaises(ValueError,run,d)
