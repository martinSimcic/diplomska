"""Normalize historical returns without mixing primaries, totals or fusion lines."""
from pathlib import Path
import re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
STATES = dict(zip(
    'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split(),
    ['Alabama','Alaska','Arizona','Arkansas','California','Colorado','Connecticut','Delaware','District of Columbia','Florida','Georgia','Hawaii','Idaho','Illinois','Indiana','Iowa','Kansas','Kentucky','Louisiana','Maine','Maryland','Massachusetts','Michigan','Minnesota','Mississippi','Missouri','Montana','Nebraska','Nevada','New Hampshire','New Jersey','New Mexico','New York','North Carolina','North Dakota','Ohio','Oklahoma','Oregon','Pennsylvania','Rhode Island','South Carolina','South Dakota','Tennessee','Texas','Utah','Vermont','Virginia','Washington','West Virginia','Wisconsin','Wyoming']))
EV = dict(zip(STATES, [9,3,11,6,54,10,7,3,3,30,16,4,4,19,11,6,6,8,8,4,10,11,15,10,6,10,4,5,6,4,14,5,28,16,3,17,7,8,19,4,9,3,11,40,6,3,13,12,4,10,3]))
assert sum(EV.values()) == 538

def party_group(value):
    s = str(value).strip().upper()
    if s.endswith('(DEMOCRATIC)') or s.endswith('(DEMOCRATIC PARTY CANDIDATE)') or s.startswith('DEMOCRATIC-'):
        return 'D'
    if s.endswith('(REPUBLICAN)') or s.endswith('(REPUBLICAN PARTY CANDIDATE)'):
        return 'R'
    if s in {'D','DNL','D-NPL','DEM-NPL','DEMOCRAT','DEMOCRATIC','DEMOCRATIC-FARMER-LABOR','DEMOCRAT-FARMER-LABOR','DFL'}:
        return 'D'
    if s in {'R','REPUBLICAN'}:
        return 'R'
    return 'O'

def medsl(path, office):
    try:
        d = pd.read_csv(path)
    except UnicodeDecodeError:
        d = pd.read_csv(path, encoding='latin1')
    d.columns = d.columns.str.lower()
    if 'party_simplified' in d:
        d['party']=d.party_simplified
        # The 2024 state-level file has blank mode labels in Arizona; each
        # candidate appears once, and totals match the House Clerk compilation.
        d['mode']=d['mode'].fillna('TOTAL')
    if 'votes' in d:
        d['candidatevotes']=d.votes
    if 'stage' in d:
        d = d[d.stage.astype(str).str.lower().eq('gen')]
    for flag in ['special','runoff']:
        if flag in d:
            d = d[~d[flag].astype(str).str.lower().eq('true')]
    if 'mode' in d:
        d = d[d['mode'].astype(str).str.lower().eq('total')]
    district = pd.to_numeric(d['district'],errors='coerce').fillna(0).astype(int) if office == 'house' else 0
    return pd.DataFrame({'year': d.year, 'state': d.state_po, 'district': district, 'office': office,
                         'candidate': d.candidate.fillna('Write-in'), 'party': d.party.map(party_group),
                         'votes': pd.to_numeric(d.candidatevotes, errors='coerce'), 'source': path.name})

def fec(path, year, sheet, office):
    d = pd.read_excel(path, sheet_name=sheet)
    d.columns = [str(c).strip() for c in d.columns]
    namecol = 'LAST NAME,  FIRST' if office == 'president' else 'CANDIDATE NAME'
    votecol = 'GENERAL RESULTS' if office == 'president' else 'GENERAL VOTES'
    d = d[d['STATE ABBREVIATION'].isin(STATES) & d[namecol].notna()].copy()
    if office=='senate':
        d=d[d.DISTRICT.astype(str).str.strip().eq('S')]
    votes = pd.to_numeric(d[votecol], errors='coerce')
    # General returns are a consistently defined first-round target. Runoff/RCV
    # contests are retained in provenance but excluded from D/R evaluation below.
    district = pd.to_numeric(d.DISTRICT, errors='coerce').fillna(0).astype(int) if office == 'house' else 0
    return pd.DataFrame({'year': year, 'state': d['STATE ABBREVIATION'], 'district': district,
                         'office': office, 'candidate': d[namecol], 'party': d.PARTY.map(party_group),
                         'votes': votes, 'source': path.name})

def clerk(path):
    import pdfplumber
    reverse = {v.upper(): k for k,v in STATES.items()}
    rows, state, office, district, senate_term = [], None, None, 0, 0
    last_candidate, last_party = None, None
    with pdfplumber.open(path) as doc:
        for page in doc.pages:
            text = page.extract_text() or ''
            for line in text.splitlines():
                plain = line.split('\u2014')[0].split('�')[0].strip()
                if plain in reverse:
                    if state != reverse[plain]:
                        state, office, district, senate_term = reverse[plain], None, 0, 0
                    continue
                if line.startswith('Recapitulation') or line.startswith('RECAPITULATION'):
                    office = None
                elif line.startswith('FOR PRESIDENTIAL ELECTORS'):
                    office, district = 'president', 0
                elif line.startswith('FOR UNITED STATES SENATOR'):
                    office, district = 'senate', 0
                elif line.startswith('FOR UNITED STATES REPRESENTATIVE'):
                    office, district = 'house', 0
                elif line.startswith('FOR '):
                    office=None
                elif line.startswith('(For ') and office == 'senate':
                    senate_term += 1
                if not office or state is None:
                    continue
                m = re.match(r'^(\d+)\.\s+', line)
                if m and office == 'house':
                    district = int(m.group(1))
                m = re.match(r'^(.+?)\s*\.{3,}\s*([\d,]+|Unopposed|\(1\))\s*$', line, re.I)
                if not m:
                    continue
                label, vote = m.groups()
                label = re.sub(r'^\d+\.\s*', '', label).strip()
                if any(x in label.lower() for x in ['blank','ballots','total','votes']):
                    continue
                if office == 'president':
                    candidate, party = label, party_group(label)
                else:
                    if ',' not in label:
                        if last_candidate and label in {'Working Families','Conservative','Independent'}:
                            candidate, party = last_candidate, last_party
                        else:
                            continue
                    else:
                        candidate, labelparty = label.rsplit(',',1)
                        party = party_group(labelparty)
                        last_candidate, last_party = candidate, party
                # Distinguish Nebraska's two Senate seats in the raw table.
                rows.append({'year':2024,'state':state,'district':senate_term if office=='senate' else district,
                             'office':office,'candidate':candidate.strip(),'party':party,
                             'votes':int(vote.replace(',','')) if vote[0].isdigit() else 0,'source':path.name})
    return pd.DataFrame(rows)

def aggregate(candidates):
    c = candidates.dropna(subset=['votes']).copy()
    c = c[c.state.isin(STATES) & (c.votes >= 0)]
    # Combine fusion lines by candidate, assigning minor-party lines to that
    # candidate's D/R affiliation where known, but never including combined totals.
    keys = ['year','state','district','office']
    c['candidate'] = c.candidate.astype(str).str.strip().str.upper()
    groups = c.groupby(keys + ['candidate'], dropna=False)
    alias = groups.party.transform(lambda v: 'D' if 'D' in set(v) else ('R' if 'R' in set(v) else 'O'))
    c['party'] = alias
    summed = c.groupby(keys + ['party']).votes.sum().unstack('party',fill_value=0)
    for col in ['D','R','O']:
        if col not in summed:
            summed[col]=0
    out = summed.reset_index().rename(columns={'D':'dem_votes','R':'rep_votes','O':'other_votes'})
    out['two_party_share'] = out.dem_votes / (out.dem_votes + out.rep_votes).replace(0,np.nan)
    out['margin'] = 100 * (2*out.two_party_share-1)
    out['contested'] = (out.dem_votes>0)&(out.rep_votes>0)
    out['unit'] = out.apply(lambda r: f'{r.state}-{int(r.district):02}' if r.office=='house' else (f'{r.state}-S{int(r.district)}' if r.office=='senate' else r.state), axis=1)
    return out.sort_values(['office','year','unit']).reset_index(drop=True)

def prepare():
    raw = ROOT/'data/raw'
    allrows = [medsl(raw/f'{o}_history.csv',o) for o in ['president','house','senate']]
    for year, sheets in [(2020, {'president':'9. 2020 Pres General Results','house':'13. US House Results by State','senate':'12. US Senate Results by State'}),
                         (2022, {'house':'8. US House Results by State','senate':'7. US Senate Results by State'})]:
        for office,sheet in sheets.items():
            allrows.append(fec(raw/f'fec_{year}.xlsx',year,sheet,office))
    current=clerk(raw/'clerk_2024.pdf')
    allrows.append(current[current.office!='president'])
    allrows.append(medsl(raw/'president_2024.csv','president'))
    candidates = pd.concat(allrows,ignore_index=True)
    out = aggregate(candidates)
    processed = ROOT/'data/processed'
    processed.mkdir(parents=True,exist_ok=True)
    candidates.to_csv(processed/'candidates.csv',index=False)
    out.to_csv(processed/'returns.csv',index=False)
    print(out.groupby(['office','year']).size().tail(15).to_string())
    return out

if __name__ == '__main__':
    prepare()
