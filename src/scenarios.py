"""Joint electoral paths, conditional events and turnout accounting."""
from collections import Counter
import numpy as np

def summarize(margins,weights,threshold,held=0,other_held=0,total=None):
    margins=np.asarray(margins); weights=np.asarray(weights,dtype=int)
    if len(weights)!=margins.shape[1] or np.any(weights<=0):
        raise ValueError('Positive allocation weight required for every unit')
    wins=margins>0
    seats=held+wins@weights
    total=int(held+other_held+sum(weights)) if total is None else total
    # With complementary D/R control thresholds a Senate 50/50 can be resolved
    # by the stated VP assumption; a 269/269 College is explicitly unresolved.
    rep_threshold=total-threshold+1 if total==100 else threshold
    dem=seats>=threshold
    rep=(total-seats)>=rep_threshold
    unresolved=~(dem|rep)
    return {'dem_win_probability':float(dem.mean()),'rep_win_probability':float(rep.mean()),
            'unresolved_probability':float(unresolved.mean()),
            'dem_total_interval_90':np.quantile(seats,[.05,.5,.95]).tolist(),
            'dem_race_probabilities':wins.mean(axis=0).tolist(),
            'margin_interval_90':np.quantile(margins,[.05,.5,.95],axis=0).T.tolist(),
            'draws':len(margins),'mc_se_dem_win':float(np.sqrt(dem.mean()*(1-dem.mean())/len(margins)))}

def uniform_threshold(margins,weights,threshold,held=0):
    """Per-draw D-R margin shift (percentage points) to reach a majority."""
    weights=np.asarray(weights)
    need=threshold-held
    if need<=0:
        return {'always_wins':True,'threshold_interval_90':None}
    if need>weights.sum():
        return {'impossible':True,'threshold_interval_90':None}
    order=np.argsort(-np.asarray(margins),axis=1)
    sorted_margin=np.take_along_axis(margins,order,axis=1)
    cumulative=np.cumsum(weights[order],axis=1)
    tipping=(cumulative>=need).argmax(axis=1)
    needed=-sorted_margin[np.arange(len(margins)),tipping]
    return {'threshold_interval_90':np.quantile(needed,[.05,.5,.95]).tolist(),
            'unit':'D-minus-R margin percentage points',
            'interpretation':'Uniform additive margin scenario; not a causal campaign effect.'}

def condition(margins,constraints,min_draws=500):
    keep=np.ones(len(margins),dtype=bool)
    for index,party in constraints.items():
        if party not in {'D','R'}:
            raise ValueError('Condition party must be D or R')
        if not 0<=int(index)<margins.shape[1]:
            raise ValueError('Unknown electoral unit')
        keep&=(margins[:,int(index)]>0) if party=='D' else (margins[:,int(index)]<0)
    n=int(keep.sum())
    return (margins[keep] if n>=min_draws else None),{'retained_draws':n,'event_probability':float(keep.mean()),
                                                    'sufficient':n>=min_draws,'minimum_draws':min_draws}

def paths(margins,units,weights,threshold,held=0,party='D',limit=5):
    signed=np.asarray(margins) if party=='D' else -np.asarray(margins)
    probs=(signed>0).mean(axis=0)
    # A limited conditional universe: outside races fixed at marginal favorites.
    competitive=np.flatnonzero((probs>.1)&(probs<.9))
    competitive=sorted(competitive,key=lambda i:abs(probs[i]-.5))[:12]
    outside=[i for i in range(len(units)) if i not in competitive]
    assumed=[i for i in outside if probs[i]>=.5]
    base=held+sum(weights[i] for i in assumed)
    outside_event=np.ones(len(margins),dtype=bool)
    for i in outside:
        outside_event&=(signed[:,i]>0) if i in assumed else (signed[:,i]<0)
    bits=np.zeros(len(margins),dtype=int)
    for j,i in enumerate(competitive):
        bits|=(signed[:,i]>0).astype(int)<<j
    frequencies=Counter(bits[outside_event].tolist())
    combinations=[]
    for mask in range(1<<len(competitive)):
        selected=[competitive[j] for j in range(len(competitive)) if mask&(1<<j)]
        score=base+sum(weights[i] for i in selected)
        if score<threshold or any(score-weights[i]>=threshold for i in selected):
            continue
        combinations.append({'units':[units[i] for i in selected],'total':int(score),
                             'joint_event_probability':frequencies[mask]/len(margins)})
    combinations.sort(key=lambda x:x['joint_event_probability'],reverse=True)
    return {'party':party,'assumed_wins':[units[i] for i in assumed],
            'assumed_losses':[units[i] for i in outside if i not in assumed],
            'competitive_universe':[units[i] for i in competitive],'base_total':int(base),
            'paths':combinations[:limit],
            'caveat':'Minimal coalitions within at most 12 competitive units; other outcomes fixed. Paths are not exhaustive or additive.'}

def turnout_share(cells):
    """Cells must be mutually exclusive; preferences are conditional on voting."""
    if not cells:
        raise ValueError('Provide voter groups with population, turnout and support')
    denominator=0.; numerator=0.; validated=[]
    for c in cells:
        n=float(c['population']); t=float(c['turnout']); p=float(c['dem_support'])
        q=float(c.get('two_party_fraction',1))
        if not np.isfinite([n,t,p,q]).all() or n<0 or not 0<=t<=1 or not 0<=p<=1 or not 0<=q<=1:
            raise ValueError('Population must be nonnegative; turnout and support must be in [0,1]')
        denominator+=n*t*q; numerator+=n*t*q*p
        validated.append((c.get('name','group'),n,t,p,q))
    if denominator<=0:
        raise ValueError('The scenario must include some voters')
    thresholds=[]; lead=2*numerator-denominator
    for name,n,t,p,q in validated:
        other=lead-n*t*q*(2*p-1)
        support=.5-other/(2*n*t*q) if n*t*q>0 else None
        turnout=-other/(n*q*(2*p-1)) if n*q>0 and p!=.5 else None
        thresholds.append({'group':name,'dem_support_tie_threshold':support,
                           'turnout_tie_threshold':turnout,'turnout_favors':'D' if p>.5 else ('R' if p<.5 else 'neither'),
                           'support_threshold_feasible':support is not None and 0<=support<=1,
                           'turnout_threshold_feasible':turnout is not None and 0<=turnout<=1})
    return {'dem_two_party_share':numerator/denominator,'margin':100*(2*numerator/denominator-1),
            'expected_two_party_voters':denominator,
            'group_thresholds':thresholds,
            'caveat':'User-supplied accounting scenario. No fitted demographic or causal inference.'}
