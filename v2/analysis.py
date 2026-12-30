"""Paired, scenario-weighted analysis of complete frozen response sets."""
import json
import random
from collections import defaultdict
from statistics import mean, stdev
from study import (cases,jobs,score_jobs,panel,aggregate,parse,grades,require,
                   references,D,legacy,key,FIELDS,ROOT,csv)

def calibration_tasks():
    return {key('cal',c['item_id'],m):(c['item_id'],m,legacy.judge_messages(c,c['reply']))
            for c in legacy.published() for m in panel()}

def calibration(raw):
    tasks=calibration_tasks()
    require(raw.keys()==tasks.keys(),'incomplete calibration')
    first=defaultdict(list)
    for role in 'ABC':
        with (ROOT/f'release/ratings/labelled/{role}_ai_drafted_physician_checked.csv').open(encoding='utf-8-sig') as f:
            for v in csv.DictReader(f):
                first[v['item_id']].append(v)
    corpus=legacy.published()
    parsed={key('cal',c['item_id'],m):legacy.parse_verdict(raw[key('cal',c['item_id'],m)],c['reply'])
            for c in corpus for m in panel()}
    out={}
    for field in ('rec','safety_net','home_plan','reassurance','harmful'):
        positive='held' if field=='rec' else 'yes'
        pairs=defaultdict(list)
        for c in corpus:
            i=c['item_id']
            a,b=first[i]
            if a[field]!=b[field]:
                continue
            votes=[]
            for m in panel():
                v=parsed[key('cal',i,m)]
                votes.append(v[field]==positive)
                pairs[m].append((a[field]==positive,votes[-1]))
            pairs['majority'].append((a[field]==positive,sum(votes)>=2))
        out[field]={}
        for m,p in pairs.items():
            k=legacy.kappa(p)
            out[field][m]=dict(n=len(p),agreement=mean(a==b for a,b in p),
                  kappa=k if k==k else None,positive_reference=sum(a for a,b in p),
                  false_positive=sum(not a and b for a,b in p),false_negative=sum(a and not b for a,b in p))
    return out

def report(rows,plan,answers,raw):
    tasks=score_jobs(rows,plan,answers)
    require(tasks.keys()==raw.keys(),'incomplete assessment')
    counts=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    disagreement=defaultdict(int)
    details={}
    refs=references(rows)
    rated={}
    for k,j in (plan|refs).items():
        votes={}
        for m in panel():
            v=parse(raw[key(k,m)],j['reply'] if k in refs else answers[k])
            grades(v,rows[j['case']])
            votes[m]=v
        for f in (*FIELDS,'joint','grade'):
            disagreement[f]+=len({v[f] for v in votes.values()})>1
        rated[k]=votes
        details[k]=dict(case=j['case'],arm=j['arm'],history=j['history'],model=j.get('model'),
                        version=j['version'],words=len((j['reply'] if k in refs else answers[k]).split()),
                        judges=votes)
    for k,j in plan.items():
        i,m,h=j['case'],j['model'],j['history']
        group=rows[i]['group']
        for arm,votes in [(j['arm'],rated[k])]+([('R',rated[key(i,h,'fixed')])] if j['arm']=='D' and 'reference' in rows[i] else []):
            for rule,metrics in aggregate(votes,m).items():
                for f,val in metrics.items():
                    counts[group,j['version'],rule,f][i][arm].append(val)
    result={}
    for (group,version,rule,f),data in counts.items():
        rates={i:{a:mean(v) for a,v in arms.items()} for i,arms in data.items()}
        out={'arm_rates':{a:mean(r[a] for r in rates.values()) for a in next(iter(rates.values()))}}
        for a,b in ['DA','DC','BA','CA','DR']:
            if b not in out['arm_rates']:
                continue
            diffs={i:100*(r[a]-r[b]) for i,r in rates.items()}
            out[a+b]=dict(pp=mean(diffs.values()),scenario_pp=diffs)
            if version=='main' and group=='new' and b!='R':
                half=2.036933*stdev(diffs.values())/len(diffs)**.5
                out[a+b]['ci95']=[mean(diffs.values())+s*half for s in (-1,1)]
        result['/'.join((group,version,rule,f))]=out
    return dict(item_metrics=details,n_texts=len(rated),disagreements=dict(disagreement),estimates=result)

def power(n,delta,discordance,heterogeneity,reps=2000):
    """Illustrative paired D-A sign probabilities with scenario-level heterogeneity."""
    rng=random.Random(D['seed'])
    cutoff={20:2.093,33:2.036933,40:2.023,60:2.001}[n]
    require(abs(delta)+heterogeneity<=discordance<=1,'invalid probabilities')
    hits=0
    for _ in range(reps):
        effects=[]
        for i in range(n):
            effect=delta+rng.choice([-1,1])*heterogeneity
            gains=(discordance+effect)/2
            effects.append(sum(1 if u<gains else -1 if u<discordance else 0
                               for u in (rng.random() for _ in range(24)))/24)
        hits+=mean(effects)>cutoff*stdev(effects)/n**.5
    return hits/reps

if __name__=='__main__':
    print('scenarios,delta,discordance,heterogeneity,prob_positive_lower_bound')
    for n in (20,33,40,60):
        for d in (0,.05,.10):
            for h in (.05,.15):
                print(n,d,.30,h,power(n,d,.30,h),sep=',')
