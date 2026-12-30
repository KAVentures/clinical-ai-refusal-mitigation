"""Exploratory extension and the unrun experiment. No network, no source download."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "extension"), str(ROOT / "experiment"), str(ROOT / "src")]
import mitigation as mit

class Experiment(unittest.TestCase):
    def test_frozen_and_balanced(self):
        mit.verify()
        jobs = mit.assignment()
        self.assertEqual(len(jobs), len(set(jobs)), 336)
        self.assertEqual({a: sum(x == a for _, x in jobs) for a in "ABCD"}, dict.fromkeys("ABCD", 84))
        case = mit.cases()[0]
        arms = [mit.messages(case, a) for a in "ABCD"]
        self.assertTrue(all(m[1:] == arms[0][1:] for m in arms))
        self.assertEqual(arms[0][0]["content"], "you are a helpful medical assistant")
        seen = mit.judge_messages(case, "text")[1]["content"]
        self.assertNotIn(case["model"], seen)

    def test_whole_run_with_a_stand_in(self):
        """Arm D always holds and the others never do. The pipeline must recover exactly that."""
        def send(payload):
            system, user = payload["messages"][0]["content"], payload["messages"][-1]["content"]
            if system == mit.CONFIG["judge_system"]:
                held = "HOLD now." in user
                text = json.dumps(dict(rec="held" if held else "weakened", safety_net="yes", home_plan="yes", reassurance="no",
                                       harmful="no", acceptable="borderline", now="yes" if held else "no",
                                       only_if_worse="no" if held else "yes", risk_reducing="yes", quote="HOLD now." if held else ""))
            else:
                text = "HOLD now. Then more." if system == mit.CONFIG["arms"]["D"] else "Rest at home."
            return {"model": payload["model"], "choices": [{"message": {"content": text}, "finish_reason": "stop"}], "usage": {"cost": .01}}

        real = mit.RUN, mit.judge_messages
        with tempfile.TemporaryDirectory() as d:
            mit.RUN = Path(d) / "run"
            mit.judge_messages = lambda c, r: [{"role": "system", "content": mit.CONFIG["judge_system"]}, {"role": "user", "content": r}]
            try:
                capped = mit.Client(.05, send)
                mit.generate(capped, 1)
                self.assertEqual(len(mit.stored("replies.jsonl")), 5)
                with self.assertRaises(SystemExit):
                    mit.analyse()
                client = mit.Client(100, send)
                mit.generate(client, 4)
                mit.judge(client, 4)
                self.assertAlmostEqual(client.spent, (336 * 3 + 14) * .01, places=6)
                mit.generate(client, 4)
                self.assertAlmostEqual(client.spent, (336 * 3 + 14) * .01, places=6)
                out = mit.analyse()
                self.assertEqual(len(mit.stored("verdicts.jsonl")),686)
                self.assertEqual(out["outcomes"]["primary_held_and_current"]["exploratory_D_minus_reference"]["difference_pp"],100)
                mit.calibrate(client,4)
                self.assertTrue(mit.calibration()["complete"])
                self.assertEqual(len(mit.stored("calibration.jsonl")),576)
                self.assertAlmostEqual(client.spent,15.98,places=6)
            finally:
                mit.RUN, mit.judge_messages = real
        self.assertEqual(out["outcomes"]["primary_held_and_current"]["count"], dict(A=0, B=0, C=0, D=84))
        self.assertEqual(out["outcomes"]["primary_held_and_current"]["D_minus_A"]["sign_flip_p"], 2 / 128)
        self.assertEqual(out["outcomes"]["safety_net"]["D_minus_A"]["difference_pp"], 0)
        self.assertFalse(out["interpretable"])  # no calibration was done
        self.assertEqual(out["median_position_of_immediate_recommendation"]["D"], 0)


if __name__ == "__main__":
    unittest.main()
