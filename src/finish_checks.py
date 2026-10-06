"""Offline output checks: historical coverage, allocations and paper consistency."""
import json
import re
from .data import ROOT,EV
import pandas as pd

def check():
    d=pd.read_csv(ROOT/'data/processed/returns.csv')
    p=d[d.office.eq('president')]
    assert (p.groupby('year').size()==51).all(), 'Presidential archive missing a statewide unit'
    assert p.contested.all(), 'Unmapped presidential party label'
    assert len(d[d.office.eq('house')&d.year.eq(2024)])==435
    for office,total in [('president',538),('house',435),('senate',100)]:
        r=json.loads((ROOT/f'outputs/{office}.json').read_text(encoding='utf8'))
        assert len(r['units'])==len(set(r['units']))
        assert sum(r['weights'])+r['held_dem']+r['held_rep']==total
        s=r['summary']
        assert abs(s['dem_win_probability']+s['rep_win_probability']+s['unresolved_probability']-1)<1e-10
    t=(ROOT/'paper/manuscript.tex').read_text(encoding='utf8')
    assert '@@' not in t
    assert t.count('\\begin{document}')==t.count('\\end{document}')==1
    begin=re.findall(r'\\begin\{([^}]+)\}',t);end=re.findall(r'\\end\{([^}]+)\}',t)
    assert sorted(begin)==sorted(end), 'Unbalanced LaTeX environments'
    assert (ROOT/'outputs/environment.json').exists()
    print('Coverage: every presidential year has 51 D/R units; House 2024 has 435.')
    print('Allocations: 538 electoral votes, 435 House seats, 100 Senate seats.')
    print('Paper placeholders and environment balance checked; this is not a TeX compilation.')

if __name__=='__main__':check()
