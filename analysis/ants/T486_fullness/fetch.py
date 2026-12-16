"""Retrieve the open empirical Figure 2 CSV from eLife. No data edits."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
URL = 'https://cdn.elifesciences.org/articles/77659/elife-77659-fig2-data1-v1.csv'
FILE = Path(__file__).resolve().parent/URL.split('/')[-1]
EXPECTED = '9b5b7417e7a440f51af1ad1ab135defd68171a70d8ce69245eb11761cfbbb39c'

def verify(data):
    if sha256(data).hexdigest() != EXPECTED:
        raise ValueError('Different source version. Check before reusing this analysis.')

if __name__ == '__main__':
    if FILE.exists():
        verify(FILE.read_bytes())
    else:
        with urlopen(URL,timeout=25) as source:
            data=source.read(1000000)
        verify(data)
        with FILE.open('xb') as f:
            f.write(data)
    print(FILE.name, FILE.stat().st_size, EXPECTED)
