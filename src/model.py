"""Gaussian Bayesian hierarchy on logit D/R vote share.

Hyperparameters are empirical-Bayes estimates, not a full MCMC posterior.
Election effects are integrated in the training posterior and shared in draws.
"""
from dataclasses import dataclass
import numpy as np
import pandas as pd

def logit(p):
    p = np.clip(np.asarray(p,dtype=float),.005,.995)
    return np.log(p/(1-p))

def sigmoid(z):
    return 1/(1+np.exp(-np.clip(z,-35,35)))

def admin(year):
    # Party holding the presidency immediately before each November election.
    for end,party in [(1980,1),(1992,-1),(2000,1),(2008,-1),(2016,1),(2020,-1),(2024,1),(2028,-1)]:
        if year<=end:
            return party
    raise ValueError('Presidential party must be supplied for dates after 2028')

def feature_rows(returns,office):
    d = returns[(returns.office==office)&returns.contested].copy()
    # Keep regular Senate contests only; special elections need separate seat IDs.
    if office=='senate':
        d = d[d.district.eq(0)]
    interval = {'president':4,'house':2,'senate':6}[office]
    lookup = {(r.year,r.unit):r.two_party_share for r in d.itertuples()}
    d['previous_share'] = [lookup.get((r.year-interval,r.unit),np.nan) for r in d.itertuples()]
    if office=='house':
        # District numbers do not identify the same population across decennial maps.
        d = d[(d.year % 10)!=2]
    return d.dropna(subset=['previous_share']).reset_index(drop=True)

@dataclass
class BayesianModel:
    office: str
    states: list
    years: list
    mean: np.ndarray
    covariance: np.ndarray
    local_sd: float
    national_sd: float
    state_sd: float

    def design(self,rows):
        X=np.zeros((len(rows),3+len(self.states)+len(self.years)))
        X[:,0]=1
        X[:,1]=logit(rows.previous_share)
        X[:,2]=[admin(int(y)) if int(y)%4==2 and self.office!='president' else 0 for y in rows.year]
        for i,r in enumerate(rows.itertuples()):
            if r.state in self.states:
                X[i,3+self.states.index(r.state)]=1
            if int(r.year) in self.years:
                X[i,3+len(self.states)+self.years.index(int(r.year))]=1
        return X

    @classmethod
    def fit(cls,rows,office):
        if rows.year.nunique()<3 or len(rows)<30:
            raise ValueError('Need at least three earlier election cycles and 30 training races')
        residual=logit(rows.two_party_share)-logit(rows.previous_share)
        cycle=pd.Series(residual,index=rows.index).groupby(rows.year).mean()
        within=residual-np.array([cycle.loc[y] for y in rows.year])
        # Robust dispersion; floors avoid learning unjustified certainty.
        floors={'president':(.07,.10),'house':(.18,.10),'senate':(.28,.12)}
        local=max(floors[office][0],float(np.quantile(np.abs(within-np.median(within)),.5)*1.4826))
        national=max(floors[office][1],float(cycle.std(ddof=1)))
        states=sorted(rows.state.unique()); years=sorted(int(y) for y in rows.year.unique())
        n=3+len(states)+len(years)
        m=cls(office,states,years,np.zeros(n),np.eye(n),local,national,.04 if office=='president' else .08)
        X=m.design(rows); y=logit(rows.two_party_share)
        prior_mean=np.zeros(n);prior_mean[1]=1
        prior_sd=np.array([.5,.35,.2]+[.2]*len(states)+[national]*len(years))
        precision=np.diag(1/prior_sd**2)+X.T@X/local**2
        m.covariance=np.linalg.inv(precision)
        m.mean=np.linalg.solve(precision,prior_mean/prior_sd**2+X.T@y/local**2)
        return m

    def draw(self,rows,draws=10000,seed=20261006,long_range=False):
        if draws<100:
            raise ValueError('At least 100 predictive draws are required')
        if any(int(y) in self.years for y in rows.year):
            raise ValueError('Predictive draws must concern entirely held-out election years')
        rng=np.random.default_rng(seed)
        beta=rng.multivariate_normal(self.mean,self.covariance,size=draws)
        z=beta@self.design(rows).T
        for year in rows.year.unique():
            idx=np.flatnonzero(rows.year.to_numpy()==year)
            sd=self.national_sd*(1.5 if long_range else 1)
            z[:,idx]+=rng.normal(0,sd,(draws,1))
            for state in rows.iloc[idx].state.unique():
                ix=np.flatnonzero((rows.year.to_numpy()==year)&(rows.state.to_numpy()==state))
                z[:,ix]+=rng.normal(0,self.state_sd,(draws,1))
        z+=rng.normal(0,self.local_sd,z.shape)
        if 'imputed' in rows:
            idx=np.flatnonzero(rows.imputed.to_numpy(dtype=bool))
            z[:,idx]+=rng.normal(0,.5,(draws,len(idx)))
        return 100*(2*sigmoid(z)-1)

    def metadata(self):
        return {'method':'empirical-Bayes Gaussian hierarchical logit model',
                'local_sd_logit':self.local_sd,'national_sd_logit':self.national_sd,
                'state_sd_logit':self.state_sd,'training_years':self.years,
                'limitations':['Variance hyperparameters treated as fixed.',
                               'No contemporary polls, economic or demographic predictors in this baseline.',
                               'Third-party, same-party, runoff and ranked-choice outcomes require separate models.']}
