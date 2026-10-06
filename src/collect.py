"""Download public source files; keep URLs, hashes and download dates."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'president_history': 'https://raw.githubusercontent.com/MEDSL/constituency-returns/master/1976-2016-president.csv',
    'house_history': 'https://raw.githubusercontent.com/MEDSL/constituency-returns/master/1976-2018-house.csv',
    'senate_history': 'https://raw.githubusercontent.com/MEDSL/constituency-returns/master/1976-2018-senate.csv',
    'president_2024': 'https://raw.githubusercontent.com/MEDSL/2024-elections-official/main/2024-president-state.csv',
    'senate_2024': 'https://raw.githubusercontent.com/MEDSL/2024-elections-official/main/2024-senate-state.csv',
    'fec_2020': 'https://www.fec.gov/resources/cms-content/documents/federalelections2020.xlsx',
    'fec_2022': 'https://www.fec.gov/resources/cms-content/documents/federalelections2022.xlsx',
    'clerk_2024': 'https://clerk.house.gov/member_info/electionInfo/2024/statistics2024.pdf',
    'maine_cd_2024': 'https://www.maine.gov/sos/sites/maine.gov.sos/files/inline-files/President%20and%20Vice%20President%20by%20Congressional%20District%202024.xlsx',
}

def collect(names=None):
    raw = ROOT / 'data' / 'raw'
    raw.mkdir(parents=True, exist_ok=True)
    manifest_path = raw / 'manifest.json'
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    failed = []
    for name in names or [key for key in SOURCES if key != 'maine_cd_2024']:
        url = SOURCES[name]
        dest = raw / (name + Path(url).suffix)
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'ElectionResearch/0.1 (public academic data)'})
            with urllib.request.urlopen(request, timeout=60) as response:
                content = response.read()
            if not content or content.lstrip().startswith(b'<!DOCTYPE'):
                raise ValueError('Expected data, received an empty file or HTML')
            dest.write_bytes(content)
            manifest[name] = {'url': url, 'downloaded_at': datetime.now(timezone.utc).isoformat(),
                              'sha256': hashlib.sha256(content).hexdigest(), 'bytes': len(content)}
            print(f'{name}: {len(content):,} bytes')
        except Exception as exc:
            failed.append(name)
            print(f'{name}: FAILED ({exc})')
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    if failed:
        raise SystemExit('Failed sources: ' + ', '.join(failed))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--sources', nargs='+', choices=list(SOURCES))
    collect(p.parse_args().sources)
