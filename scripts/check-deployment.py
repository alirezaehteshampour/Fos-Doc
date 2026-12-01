#!/usr/bin/env python3
"""Validate a running docs deployment, including its /document asset boundary."""
from html.parser import HTMLParser
from pathlib import Path
import argparse
import concurrent.futures
import json
import urllib.request
import urllib.error
from urllib.parse import urljoin

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('url', help='Documentation mount, e.g. http://127.0.0.1:3010/document')
args=parser.parse_args()
base=args.url.rstrip('/')

def read(path):
    with urllib.request.urlopen(base+path,timeout=30) as response:
        return response.status,response.headers,response.read(),response.url

routes=['/','/analysis','/analysis/market','/analysis/giveaways','/analysis/economics']
for file in (ROOT/'content/docs').rglob('*.mdx'):
    slug=file.relative_to(ROOT/'content/docs').with_suffix('').as_posix()
    if slug.endswith('/index'):slug=slug[:-6]
    if slug=='index':slug=''
    routes.append('/docs'+('/'+slug if slug else ''))

def check_page(path):
    status,headers,data,url=read(path)
    assert status==200 and 'text/html' in headers.get('Content-Type','') and len(data)>1000,path
    assert '/document/document/' not in data.decode(),path

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(check_page,routes))

for name,mime in [('whitepaper.pdf','application/pdf'),('logo.png','image/png'),('favicon.png','image/png')]:
    status,headers,data,url=read('/'+name)
    assert status==200 and data==(ROOT/'public'/name).read_bytes(),name
    if mime:assert mime in headers.get('Content-Type',''),(name,headers)
    if name.endswith('.pdf'):assert data.startswith(b'%PDF-') and 'inline' in headers.get('Content-Disposition','')


class WhitepaperViewer(HTMLParser):
    def __init__(self):
        super().__init__()
        self.embeds = []
        self.downloads = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'iframe' and attributes.get('title') == 'FOS Whitepaper PDF':
            self.embeds.append(attributes['src'])
        if tag == 'a' and attributes.get('download') == 'FOS-Whitepaper.pdf':
            self.downloads.append(attributes['href'])


_, _, data, page_url = read('/docs/whitepaper')
viewer = WhitepaperViewer()
viewer.feed(data.decode())
expected_pdf = base+'/whitepaper.pdf'
assert [urljoin(page_url, path) for path in viewer.embeds] == [expected_pdf]
assert [urljoin(page_url, path) for path in viewer.downloads] == [expected_pdf]

_,_,index,_=read('/api/search')
json.loads(index)
for obsolete in [b'VRF', b'CCIP', b'Chainlink', b'500-collectible']:
    assert obsolete not in index, obsolete
assert b'drand' in index and b'Robinhood' in index and b'archive_legacy' not in index and b'Historical documentation' not in index

for path in ['/whitepaper.tex','/archive/whitepaper-2025.pdf','/docs/archive_legacy/whitepaper','/docs/archive_legacy/technical/index']:
    try:read(path)
    except urllib.error.HTTPError as error:assert error.code==404,(path,error.code)
    else:raise AssertionError('Historical content is still served: '+path)

for path in ['/analysis/market-2025','/docs/market-insights/market-2025']:
    status,_,_,url=read(path)
    assert status==200 and url.endswith('/market'),(path,url)

print(f'PASS: {len(routes)} current pages; exact PDF/image assets; matching PDF embed and download; PDF MIME/disposition; current-only search; removed-source/history 404s; research redirects.')
