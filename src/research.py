"""Run chronological validation and explicitly labeled future baseline projections."""
from pathlib import Path
from datetime import datetime,timezone
import argparse
import json
import math
import platform
import importlib.metadata
import numpy as np
import pandas as pd
from .data import ROOT,EV,STATES
from .model import BayesianModel,feature_rows,logit,sigmoid
from .scenarios import summarize,uniform_threshold,paths

CLASS2='AL AK AR CO DE GA ID IL IA KS KY LA ME MA MI MN MS MT NE NH NJ NM NC OK OR RI SC SD TN TX VA WV WY'.split()
SPECIAL=['FL','OH']

def metrics(actual,margins):
    p=np.clip((margins>0).mean(axis=0),1/(len(margins)+1),len(margins)/(len(margins)+1))
    y=np.asarray(actual)>0; med=np.median(margins,axis=0)
    lower,upper=np.quantile(margins,[.05,.95],axis=0)
    return {'n':len(y),'accuracy':float(((p>.5)==y).mean()),'brier':float(((p-y)**2).mean()),
            'log_loss':float(-(y*np.log(p)+(1-y)*np.log(1-p)).mean()),
            'mae_margin_pp':float(np.abs(np.asarray(actual)-med).mean()),
            'coverage_90':float(((np.asarray(actual)>=lower)&(np.asarray(actual)<=upper)).mean())}

def backtest(returns,draws):
    records=[]; predictions=[]
    for office in ['president','house','senate']:
        f=feature_rows(returns,office)
        # Outcomes with third-party winners, two same-party candidates or
        # voting-rule complications cannot be evaluated as binary D/R wins.
        f=f[~f.state.isin(['AK','ME','LA'] if office!='president' else [])]
        f=f[f.other_votes < np.maximum(f.dem_votes,f.rep_votes)]
        for year in sorted(f.year.unique()):
            if year<2000 or f[f.year<year].year.nunique()<3:
                continue
            train=f[f.year<year].reset_index(drop=True); test=f[f.year==year].reset_index(drop=True)
            if test.empty:
                continue
            model=BayesianModel.fit(train,office)
            m=model.draw(test,draws,seed=10000+int(year))
            records.append({'office':office,'year':int(year),'model':'hierarchical',**metrics(test.margin,m)})
            # Historical persistence baseline with a training-only residual scale.
            rng=np.random.default_rng(int(year)); sigma=max(3,float((train.margin-100*(2*train.previous_share-1)).std()))
            naive=100*(2*test.previous_share.to_numpy()-1)+rng.normal(0,sigma,(draws,len(test)))
            records.append({'office':office,'year':int(year),'model':'persistence',**metrics(test.margin,naive)})
            p=(m>0).mean(axis=0)
            for i,r in enumerate(test.itertuples()):
                predictions.append({'office':office,'year':int(year),'unit':r.unit,'actual_margin':r.margin,
                                    'predicted_margin':float(np.median(m[:,i])),'dem_probability':float(p[i])})
    return pd.DataFrame(records),pd.DataFrame(predictions)

def future_rows(returns,office):
    latest=returns[(returns.office==office)&(returns.year==2024)].copy()
    pres=returns[(returns.office=='president')&(returns.year==2024)].set_index('state')
    if office=='president':
        rows=latest.copy(); rows['previous_share']=rows.two_party_share; rows['year']=2028; rows['weight']=rows.state.map(EV)
        rows['imputed']=False
    elif office=='house':
        if len(latest)!=435:
            raise ValueError('Cannot project a full House: expected 435 districts in latest returns')
        rows=latest.copy(); rows['previous_share']=rows.two_party_share; rows['year']=2026; rows['weight']=1
        rows['imputed']=~rows.contested
        for i,r in rows[rows.imputed].iterrows():
            rows.loc[i,'previous_share']=pres.loc[r.state,'two_party_share']
    else:
        entries=[]
        for state in CLASS2+SPECIAL:
            lagyear=2022 if state in SPECIAL else 2020
            lag=returns[(returns.office=='senate')&(returns.year==lagyear)&returns.state.eq(state)&returns.contested]
            valid=len(lag)==1
            share=float(lag.iloc[0].two_party_share) if valid else float(pres.loc[state,'two_party_share'])
            entries.append({'year':2026,'state':state,'unit':state+'-S','district':0,'previous_share':share,'weight':1,'imputed':not valid})
        rows=pd.DataFrame(entries)
    return rows.sort_values('unit').reset_index(drop=True)

def presidential_districts(rows,margins):
    district=pd.read_csv(ROOT/'data/processed/presidential_districts_2024.csv')
    rng=np.random.default_rng(1234);extra=[]; newrows=[]
    for state in ['ME','NE']:
        ix=int(np.flatnonzero(rows.state.eq(state))[0]); group=district[district.state.eq(state)]
        base=rows.iloc[ix].previous_share
        z=logit((margins[:,ix]/100+1)/2)
        group_m=[];weights=[]
        for r in group.itertuples():
            p=r.dem_votes/(r.dem_votes+r.rep_votes)
            dz=z+logit(p)-logit(base)+rng.normal(0,.08,len(margins))
            mm=100*(2*sigmoid(dz)-1);extra.append(mm);group_m.append(mm);weights.append(r.dem_votes+r.rep_votes)
            newrows.append({'year':2028,'state':state,'unit':r.unit,'district':int(r.unit[-2:]),'previous_share':p,'weight':1,'imputed':False})
        # Coherent statewide share using fixed historical two-party turnout weights.
        margins[:,ix]=np.average(np.array(group_m),axis=0,weights=weights)
        rows.loc[ix,'weight']=2
    return pd.concat([rows,pd.DataFrame(newrows)],ignore_index=True),np.column_stack([margins,*extra])

def project(returns,office,draws,polls=None,as_of='2026-10-06'):
    f=feature_rows(returns,office)
    model=BayesianModel.fit(f,office)
    rows=future_rows(returns,office)
    m=model.draw(rows,draws,long_range=office=='president')
    if office=='president':
        rows,m=presidential_districts(rows,m)
    threshold={'president':270,'house':218,'senate':51}[office]
    held=34 if office=='senate' else 0;other_held=31 if office=='senate' else 0
    weights=rows.weight.to_numpy(int);total=held+other_held+sum(weights)
    expected={'president':538,'house':435,'senate':100}[office]
    if total!=expected:
        raise ValueError(f'Incomplete allocation: {total}, expected {expected}')
    summary=summarize(m,weights,threshold,held,other_held)
    year=2028 if office=='president' else 2026
    report={'office':office,'year':year,'status':'historical_baseline_projection',
            'as_of':as_of,'generated_at':datetime.now(timezone.utc).isoformat(),'data_through':2024,
            'candidate_labels':{'D':'Democratic nominee (unspecified)','R':'Republican nominee (unspecified)'},
            'threshold':threshold,'held_dem':held,'held_rep':other_held,'total':int(total),
            'units':rows.unit.tolist(),'states':rows.state.tolist(),'weights':weights.tolist(),
            'imputed_units':rows.loc[rows.imputed,'unit'].tolist(),'model':model.metadata(),
            'summary':summary,'uniform_swing':uniform_threshold(m,weights,threshold,held),
            'paths_dem':paths(m,rows.unit.tolist(),weights,threshold,held,'D'),
            'paths_rep':paths(m,rows.unit.tolist(),weights,50 if office=='senate' else threshold,other_held,'R'),
            'assumptions':['No 2026 or 2028 polling used; not a contemporary calibrated forecast.',
                           '2026 House assumes the 2024 district map and D/R opponents in every seat.',
                           'Independent, same-party, runoff and ranked-choice contests are approximated as binary D/R scenarios.',
                           'Senate assumes 34 held Democratic-caucus seats and 31 held Republican seats; R wins a 50/50 tie.',
                           '2028 assumes the present Electoral College allocation, unchanged ME/NE districts, and no faithless electors.',
                           'ME/NE district offsets and turnout weights are fixed from certified 2024 returns.']}
    if polls is not None:
        from .polls import update
        m,poll_meta=update(m,report,polls,as_of)
        report['poll_update']=poll_meta
        if poll_meta['used_polls']:
            report['status']=poll_meta['status']
            report['summary']=summarize(m,weights,threshold,held,other_held)
            report['uniform_swing']=uniform_threshold(m,weights,threshold,held)
            report['paths_dem']=paths(m,rows.unit.tolist(),weights,threshold,held,'D')
            report['paths_rep']=paths(m,rows.unit.tolist(),weights,50 if office=='senate' else threshold,other_held,'R')
            report['assumptions'][0]='User-supplied polls were incorporated; poll-error parameters remain unvalidated.'
    return report,m,rows

def run(draws=10000,polls_path=None,as_of='2026-10-06'):
    output=ROOT/'outputs';output.mkdir(exist_ok=True)
    returns=pd.read_csv(ROOT/'data/processed/returns.csv')
    environment={'python':platform.python_version(),'platform':platform.platform(),
                 'packages':{name:importlib.metadata.version(name) for name in ['numpy','pandas','openpyxl','pdfplumber']},
                 'seed':20261006,'draws':draws,'as_of':as_of}
    (output/'environment.json').write_text(json.dumps(environment,indent=2),encoding='utf8')
    completeness={o:int(len(returns[(returns.office==o)&(returns.year==2024)])) for o in ['house','senate','president']}
    if completeness['president']!=51 or completeness['house']!=435:
        raise ValueError('Incomplete 2024 House/presidential historical dataset')
    (output/'data_quality.json').write_text(json.dumps({'latest_race_counts':completeness,
                 'readiness':'baseline_only','missing_for_current_forecast':['verified 2026 candidate roster',
                 '2026 district boundaries and reaggregated past returns','current polling snapshots and calibration',
                 'independent/same-party/RCV/runoff outcome models','fitted survey-based demographic model',
                 'empirically estimated 2028 candidate effects and long-horizon validation']},indent=2),encoding='utf8')
    polls=pd.read_csv(polls_path) if polls_path else None
    stats,pred=backtest(returns,draws)
    stats.to_csv(output/'backtests.csv',index=False);pred.to_csv(output/'backtest_predictions.csv',index=False)
    for office in ['president','house','senate']:
        report,m,rows=project(returns,office,draws,polls,as_of)
        (output/f'{office}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        np.savez_compressed(output/f'{office}_draws.npz',margins=m)
        rows.to_csv(output/f'{office}_inputs.csv',index=False)
        print(office,report['status'],len(rows),'units')
    print(stats.groupby(['office','model'])[['brier','mae_margin_pp','coverage_90']].mean().round(4).to_string())

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--draws',type=int,default=10000)
    p.add_argument('--polls');p.add_argument('--as-of',default='2026-10-06')
    args=p.parse_args();run(args.draws,args.polls,args.as_of)
