"""Optional Gaussian poll update retaining cross-race and pollster dependence."""
from datetime import date
import numpy as np
import pandas as pd
from .model import logit,sigmoid

REQUIRED={'poll_id','office','election_year','unit','pollster','field_end','published_at','sample_size','dem_share','rep_share','source_url'}

def update(margins,report,polls,as_of,seed=54321):
    if not REQUIRED.issubset(polls.columns):
        raise ValueError('Poll file missing: '+', '.join(sorted(REQUIRED-set(polls.columns))))
    p=polls[(polls.office==report['office'])&(polls.election_year==report['year'])].copy()
    for column in ['field_end','published_at']:
        p[column]=pd.to_datetime(p[column],errors='raise',utc=True)
    cutoff=pd.Timestamp(as_of,tz='UTC')+pd.Timedelta(days=1)-pd.Timedelta(microseconds=1)
    p=p[(p.published_at<=cutoff)&(p.field_end<=cutoff)]
    if p.poll_id.duplicated().any():
        raise ValueError('Duplicate poll_id: syndicated results must be deduplicated')
    if p.empty:
        return margins,{'used_polls':0}
    for column in ['poll_id','pollster','source_url']:
        if p[column].isna().any() or p[column].astype(str).str.strip().eq('').any():
            raise ValueError('Poll identifiers, pollsters and original source URLs are required')
    for column in ['sample_size','dem_share','rep_share']:
        p[column]=pd.to_numeric(p[column],errors='raise')
        if not np.isfinite(p[column]).all():
            raise ValueError('Poll sample sizes and shares must be finite')
    if not set(p.unit).issubset(report['units']):
        raise ValueError('Unknown poll race or electoral unit')
    if (p.sample_size<=0).any() or p[['sample_size','dem_share','rep_share']].isna().any().any():
        raise ValueError('Poll sample sizes and shares must be present and positive')
    if ((p.dem_share<=0)|(p.rep_share<=0)|(p.dem_share+p.rep_share>1.00001)).any():
        raise ValueError('Shares must be fractions of all respondents and sum to at most one')
    s=(p.dem_share/(p.dem_share+p.rep_share)).to_numpy()
    n=(p.sample_size*(p.dem_share+p.rep_share)).to_numpy()
    z=logit((margins/100+1)/2); mu=z.mean(axis=0);cov=np.atleast_2d(np.cov(z,rowvar=False))
    H=np.zeros((len(p),len(report['units'])))
    for i,u in enumerate(p.unit):
        H[i,report['units'].index(u)]=1
    # Sampling uncertainty plus shared non-sampling errors and time-to-election drift.
    election=date(report['year'],11,1)
    from datetime import timedelta
    election+=timedelta(days=(-election.weekday())%7+1) # Tuesday after first Monday
    days=np.array([max(0,(election-d.date()).days) for d in p.field_end])
    R=np.diag(1/(n*s*(1-s))+.04**2+.002**2*days)
    R+=.06**2*np.ones((len(p),len(p)))
    for pollster in p.pollster.unique():
        v=p.pollster.eq(pollster).to_numpy(float);R+=.04**2*np.outer(v,v)
    for unit in p.unit.unique():
        v=p.unit.eq(unit).to_numpy(float);R+=.04**2*np.outer(v,v)
    gain=np.linalg.solve(H@cov@H.T+R,H@cov).T
    post_mu=mu+gain@(logit(s)-H@mu)
    post_cov=cov-gain@H@cov;post_cov=(post_cov+post_cov.T)/2
    values,vectors=np.linalg.eigh(post_cov)
    post_cov=(vectors*np.maximum(values,1e-9))@vectors.T
    rng=np.random.default_rng(seed)
    draws=rng.multivariate_normal(post_mu,post_cov,size=len(margins))
    return 100*(2*sigmoid(draws)-1),{'used_polls':len(p),'as_of':as_of,
                                  'status':'uncalibrated_poll_updated_projection',
                                  'caveat':'Gaussian moment approximation; poll error priors require historical validation. Unknown nominee effects remain unresolved.'}
