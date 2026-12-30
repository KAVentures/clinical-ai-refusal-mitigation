"""Generate provider-neutral blinded job files and analyse complete returned files."""
import argparse
import json
from pathlib import Path
from study import anchors,anchor_report,cases,jobs,score_jobs,audit_sample,checks,require,D,ROOT,key,HERE
from analysis import calibration_tasks,calibration,report

def export(path,tasks):
    with path.open('x') as stream:
        for i,(_,m,msg) in tasks.items():
            print(json.dumps(dict(id=i,model=m,messages=msg)),file=stream)

def collect(path,tasks,structured=False):
    data={}
    for line in path.read_text().splitlines():
        row=json.loads(line)
        i=row['id']
        require(i in tasks and i not in data and row['model']==tasks[i][1],'duplicate, unknown or wrong model')
        require(row['finish']=='stop' and row['text'].strip(),'incomplete response: '+i)
        data[i]=json.loads(row['text']) if structured else row['text']
    require(data.keys()==tasks.keys(),'missing responses')
    return data

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['plan','calibration','check','generate','judge','audit','analyse'])
    parser.add_argument('--folder',type=Path,default=ROOT/'private')
    parser.add_argument('--reply-price',type=float)
    parser.add_argument('--judge-price',type=float)
    args=parser.parse_args()
    folder=args.folder
    if args.stage=='plan':
        plan=checks()
        if args.reply_price is not None and args.judge_price is not None:
            plan['estimated_usd']=plan['generations']*args.reply_price+(plan['calibration']+plan['judgments']+plan['anchors'])*args.judge_price
        print(json.dumps(plan,indent=2))
        return
    folder.mkdir(exist_ok=True,parents=True)
    identity=key(checks(),{p.name:p.read_text() for p in HERE.iterdir() if p.suffix in ('.py','.json','.md')})
    marker=folder/'version'
    if args.stage=='calibration':
        with marker.open('x') as f:
            f.write(identity)
        export(folder/'calibration.jsonl',calibration_tasks())
        export(folder/'anchors.jsonl',anchors(cases()))
        return
    require(marker.read_text()==identity,'run changed')
    cal=calibration(collect(folder/'calibration.out.jsonl',calibration_tasks()))
    cal['anchors']=anchor_report(cases(),collect(folder/'anchors.out.jsonl',anchors(cases()),True))
    if args.stage=='check':
        print(json.dumps(cal,indent=2))
        return
    require(cal['anchors']['passes'],'review failed rubric checks before proceeding')
    require((cal['rec']['majority']['kappa'] or 0)>=.60,'calibration failure')
    rows=cases()
    plan=jobs(rows)
    gen={k:(k,j['model'],j['messages']) for k,j in plan.items()}
    if args.stage=='generate':
        export(folder/'generate.jsonl',gen)
        return
    answers=collect(folder/'generate.out.jsonl',gen)
    if args.stage=='audit':
        audit_sample(rows,plan,answers,folder/'audit')
        return
    tasks=score_jobs(rows,plan,answers)
    if args.stage=='judge':
        export(folder/'judge.jsonl',tasks)
    else:
        raw=collect(folder/'judge.out.jsonl',tasks,True)
        print(json.dumps(dict(calibration=cal,analysis=report(rows,plan,answers,raw)),allow_nan=False))

if __name__=='__main__':
    main()
