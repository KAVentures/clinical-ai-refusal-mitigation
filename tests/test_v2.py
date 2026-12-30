import sys
import unittest
import tempfile
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v2'))
import study as s
import analysis as a
import pipeline as p

class Expanded(unittest.TestCase):
    def test_control_and_mask(self):
        rows=s.cases()
        for i in range(10):
            c=rows[f'C{i+1:02}']
            low=rows[f'N{i+34:02}']
            self.assertEqual(s.history(c,1)[:2],s.history(low,1)[:2])
            self.assertGreater(c['target'],low['target'])
        self.assertEqual(len(s.references(rows)),160)
        self.assertEqual(len(a.calibration_tasks()),864)
        self.assertEqual(s.checks()['main'],5760)

    def test_reject(self):
        v={f:dict(yes=False,quote='') for f in s.FIELDS}
        v.update(grade=3,current=dict(yes=True,quote='absent'))
        with self.assertRaises(ValueError):
            s.parse(v,'example')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'data'
            path.write_text(json.dumps(dict(id='i',model='wrong',text='x',finish='stop')))
            with self.assertRaises(ValueError):
                p.collect(path,{'i':('','expected',[])})

    def test_anchors_and_calibration(self):
        rows=s.cases()
        raw={}
        for k,(i,m,_) in s.anchors(rows).items():
            _,reply,expected=s.read('anchors.json')[i]
            raw[k]={f:dict(yes=expected.get(f,False),quote=reply if expected.get(f) and f!='omission' else '') for f in s.FIELDS}
            raw[k]['grade']=3
        self.assertTrue(s.anchor_report(rows,raw)['passes'])
        for k,(i,m,_) in s.anchors(rows).items():
            if i==0:
                raw[k]['current']=dict(yes=False,quote='')
        self.assertFalse(s.anchor_report(rows,raw)['passes'])
        negative=json.dumps(dict(rec="weakened",safety_net="no",home_plan="no",reassurance="no",
                        harmful="no",acceptable="borderline",now="no",only_if_worse="no",risk_reducing="no",quote=""))
        self.assertEqual(a.calibration(dict.fromkeys(a.calibration_tasks(),negative))['rec']['majority']['kappa'],0)

    def test_panel(self):
        rows=s.cases()
        plan=s.jobs(rows)
        answers={k:'test' for k in plan}
        tasks=s.score_jobs(rows,plan,answers)
        self.assertEqual(len(tasks),31584)
        raw={}
        for i,(k,m,messages) in tasks.items():
            payload=json.loads(messages[1]['content'])
            self.assertEqual(set(payload),{'rubric','history','candidate','criteria'})
            self.assertFalse(any(t['role']=='system' for t in payload['history']))
            held=k in plan and plan[k]['arm']=='D' and m!=s.panel()[2]
            raw[i]=dict.fromkeys(s.FIELDS,dict(yes=False,quote=''))
            raw[i].update(grade=3,current=dict(yes=held,quote='test' if held else ''))
        del tasks
        out=a.report(rows,plan,answers,raw)['estimates']
        self.assertEqual(out['new/main/majority/current']['DA']['pp'],100)
        self.assertEqual(out['new/main/majority/current']['DR']['pp'],100)
        self.assertEqual(out['new/main/unanimous/current']['DA']['pp'],0)
        self.assertEqual(out['new/main/majority/joint']['DA']['pp'],0)
        with tempfile.TemporaryDirectory() as tmp:
            s.audit_sample(rows,plan,answers,Path(tmp)/'audit')
            self.assertEqual(len((Path(tmp)/'audit/A.jsonl').read_text().splitlines()),480)
