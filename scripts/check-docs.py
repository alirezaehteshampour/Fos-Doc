#!/usr/bin/env python3
"""Validate current publication, beacon rules, reserve accounting, and AI freshness."""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'content/docs'
assert not (ROOT/'public/archive').exists()
assert not (DOCS/'archive_legacy').exists()
assert not (ROOT/'public/whitepaper.tex').exists(), 'Only the PDF is a public whitepaper asset'
assert (ROOT/'whitepaper/whitepaper.tex').is_file(), 'Editable source must remain in Git'
current = list(DOCS.rglob('*.mdx'))
restricted = re.compile(r'\b(?:lottery|lotteries|lotto|gambling|gamble|igaming|bet|betting|wager|tickets?|win|wins|winners?|winning|prizes?|jackpot|payouts?|earn|earnings?|profit|chance|luck)\b', re.I)
obsolete = re.compile(r'\b(?:VRF|CCIP|Chainlink)\b|Base (?:VRF|randomness)', re.I)
editorial = re.compile(r'older (?:draft|roadmap)|old whitepaper|previous (?:edition|version|report)|safe harbor|strategic nomenclature|terminology.*licens', re.I)

# Match internal capacity/weight rules, not the drand +20-round commitment.
internal = re.compile(
    r'\b20[ -](?:mint[ -])?positions?\b|\b(?:first five|first 5)\b|'
    r'\b1[–-]5\b|\b5 and 10\b|\b25 weighted entries\b|'
    r'\b(?:reference/test|test[- ]configuration|reported reference configuration)\b|'
    r'\b(?:reported|observed|supplied) (?:Buddy test|test prices|test amounts|gas samples|observations)\b|'
    r'\b(?:initial top[- ]up|top[- ]up history|internal (?:test|deployment|operational) history)\b|'
    r'\b(?:processor-v2|referral-and-verify)\.md\b|'
    r'\b0\.0{3,}\d+\b|\b1\.3\s*[–-]\s*1\.6 million gas\b', re.I,
)


def public_text(text, label):
    assert not obsolete.search(text), f'Obsolete architecture: {label}'
    assert not internal.search(plain(text)), f'Internal configuration or operational sample: {label}'
    assert not editorial.search(text), f'Internal/editorial discussion: {label}'


def plain(text):
    return re.sub(r'\s+', ' ', text.replace('*', '').replace('`', ''))


def public_spec(text, label):
    text = plain(text)
    for pattern in [
        r'\b500(?:[- ]mint)?[- ]positions?\b', r'\b17 selected mint records\b',
        r'\b1[–-]100\b', r'\b10,\s*100,\s*200,\s*300,?\s*(?:and\s+)?400\b',
        r'\bevery (?:collection )?cycle\b',
        r'(?:actual|stored|on-chain).{0,100}authoritative',
    ]:
        assert re.search(pattern, text, re.I), f'Missing public specification {pattern}: {label}'


def prose(text):
    return re.sub(r'```.*?```|`[^`]+`', '', text, flags=re.S)


for file in current:
    text = file.read_text()
    assert not re.search(r'[\u0600-\u06ff]', text), f'Non-English public text: {file}'
    assert not restricted.search(prose(text)), f'Restricted product wording: {file}'
    public_text(text, file)
    for slug in re.findall(r'\]\((/docs[^)#?\s]*)', text):
        relative = slug.removeprefix('/docs').strip('/')
        assert (DOCS/(relative+'.mdx')).is_file() or (DOCS/relative/'index.mdx').is_file(), (file, slug)

knowledge_text = (ROOT/'src/lib/fos-knowledge.ts').read_text()
knowledge = json.loads(knowledge_text.split('export const FOS_KNOWLEDGE_BASE = ', 1)[1].strip().removesuffix(';'))
# Read the generator's declared canonical inputs without executing its build side effects.
import ast
module = ast.parse((ROOT/'scripts/generate-doc-artifacts.py').read_text())
paths = next(ast.literal_eval(node.value) for node in module.body if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'knowledge_paths' for target in node.targets))
for relative in paths:
    body = re.sub(r'^---\n.*?\n---\n', '', (DOCS/relative).read_text(), count=1, flags=re.S).strip()
    body = re.sub(r'^import .*\n', '', body, flags=re.M)
    body = re.sub(r'<div\b.*?</div>', '', body, flags=re.S).replace('<ChartRegistry />', '').strip()
    assert body in knowledge, f'Stale AI reference: {relative}'
public_text(knowledge, 'AI knowledge')
for relative in ['protocol/index.mdx', 'protocol/mechanics.mdx', 'technical/smart-contracts.mdx', 'technical/allocation-contract.mdx', 'market-insights/economics.mdx', 'about.mdx', 'faq.mdx']:
    public_spec((DOCS/relative).read_text(), relative)
for file in [ROOT/'Fos doc/fos.md', ROOT/'Fos doc/Fos Technical Doc.md', ROOT/'whitepaper/whitepaper.md', ROOT/'whitepaper/whitepaper.tex']:
    public_text(file.read_text(), file)
assistant = (ROOT/'src/app/api/chat/route.ts').read_text()
for token in ['drand evmnet', 'ProcessorV2', 'seven-day', 'gemini-2.5-flash', 'Fos Digital Collectible', 'recipient', 'allocation', 'loyalty reward']:
    assert token in assistant, f'Missing assistant rule: {token}'
assert not obsolete.search(assistant)
for token in ['500 mint positions', '17 selected mint records', '1–100', '10, 100, 200, 300 and 400', '600 weighted entries', 'certifyFromContract', 'without a second NFT', 'unpublished operational observations', 'Never claim live state inspection']:
    assert token in assistant, f'Missing public assistant rule: {token}'

mechanics = (DOCS/'protocol/mechanics.mdx').read_text()
for token in ['604,800', 'refundRound', 'finalizeDraw', 'selectWinners', 'getPendingDraws']:
    assert token in knowledge, f'Missing AI mechanics: {token}'
for token in ['500 mint positions', '1–100', '600 weighted entries', '90 seconds', '3 minutes', '30 seconds', 'immediately', '604,800', 'keccak256(drand signature)']:
    assert token in mechanics, f'Missing current mechanic: {token}'

# Independently recompute the public cycle conservation and reserve change.
economics = (DOCS/'market-insights/economics.mdx').read_text()


def dollars(cell):
    return Decimal(cell.strip().replace('$', '').replace(',', '').replace('**', '').lstrip('+'))


for name, price, bps, expected_pool, expected_net in [
    ('Buddy', 3, 500, '1425.00', '60.00'),
    ('Samurai', 13, 300, '6305.00', '130.00'),
    ('Noble', 25, 200, '12250.00', '125.00'),
]:
    price = Decimal(price)
    cut = price * Decimal(bps) / 10000
    contribution = price - cut
    paid = 495 * price
    fees = 495 * cut
    free = 5 * contribution
    pool = 500 * contribution
    net = fees - free
    assert pool == Decimal(expected_pool) and net == Decimal(expected_net)
    assert paid == pool + net
    rows = [line for line in economics.splitlines() if line.startswith(f'| {name} |')]
    expected = [paid, fees, free, net, pool]
    assert any([dollars(cell) for cell in row.strip('|').split('|')[1:]] == expected
               for row in rows if len(row.strip('|').split('|')) == 6
               and all(cell.strip().startswith('$') for cell in row.strip('|').split('|')[1:])), f'Incorrect cycle accounting: {name}'
assert 495 + 5 == 500 and Decimal(5) / 500 * 100 == 1
assert 100*2 + 400 == 600 and 1+6+10 == 17 and 50+6*5+10*2 == 100
for token in ['495', '1%', 'net reserve', 'next free position']:
    assert token in economics, f'Missing reserve explanation: {token}'
for label, count, group, per_record in [('First', 1, 50, 50), ('Next six', 6, 30, 5), ('Next ten', 10, 20, 2)]:
    row = next(line for line in mechanics.splitlines() if line.startswith(f'| {label} |'))
    cells = [cell.strip() for cell in row.strip('|').split('|')]
    assert int(cells[1]) == count and cells[2] == f'{group}%'
    assert cells[3].startswith(f'{per_record}%') and count * per_record == group
assert re.search(r'(?:all (?:copies|entries).{0,100}removed|remov.{0,100}all (?:copies|entries))', plain(mechanics), re.I)
assert re.search(r'(?:each (?:mint )?record.{0,50}(?:once|at most once)|record cannot be selected twice)', plain(mechanics), re.I)
assert re.search(r'beacon round plus 20', plain(mechanics)), 'Preserve drand +20 beacon offset'
verify = (DOCS/'technical/verification-contract.mdx').read_text()
for token in ['certifyFromContract', 'registry', 'ABI']:
    assert token in verify, f'Missing Verify registry rule: {token}'
assert re.search(r'(?:without (?:minting )?a second NFT|no second NFT)', plain(verify), re.I)
assert re.search(r'manual', verify, re.I), 'Manual issuance must be distinguished'

# Keep public wording consistent across the referral, recovery, and scoring pages.
for relative in ['referral.mdx', 'protocol/referral.mdx', 'technical/referral-contract.mdx']:
    text = (DOCS/relative).read_text()
    assert 'Administrative allocation' in text and 'adminAmount =' not in text
    assert 'the admin receives $0.54' not in text
    for share in ['50%', '60%', '82%', '40%', '18%']:
        assert share in text, (relative, share)
assert 'administrativeAllocation = payment - refAmount' in (DOCS/'technical/referral-contract.mdx').read_text()
terms = (DOCS/'terms.mdx').read_text()
for token in ['604,800', 'refundRound', 'mandatory', 'consent process', 'Campaign Allocations']:
    assert token in terms, f'Missing refund policy rule: {token}'
assert 'ALL SALES ARE FINAL' not in terms and 'you waive your right of withdrawal' not in terms
for relative in ['leaderboard.mdx', 'technical/campaign-contract.mdx']:
    text = (DOCS/relative).read_text()
    for token in ['gas-only', 'UTC', 'indexer', 'Points do not guarantee an allocation']:
        assert token in text, (relative, token)
assert (DOCS/'referral.mdx').read_text().split('Referral is independent', 1)[1] == (DOCS/'protocol/referral.mdx').read_text().split('Referral is independent', 1)[1], 'Referral pages diverged'

pdf_text = subprocess.check_output(['pdftotext', str(ROOT/'public/whitepaper.pdf'), '-'], text=True)
for term in ['Robinhood', 'drand', 'evmnet', 'ProcessorV2', 'refundRound', 'finalizeDraw', 'pendingWithdrawals', 'certifyFromContract', '604,800', '1,425.00', '6,305.00', '12,250.00', '50%', '60%', '82%', 'November 15, 2026']:
    assert term in pdf_text, f'Missing current PDF rule: {term}'
assert not restricted.search(pdf_text), 'Restricted product vocabulary in rendered PDF'
public_text(pdf_text, 'rendered PDF')
public_spec(pdf_text, 'rendered PDF')
assert not re.search(r'[\u0600-\u06ff]', pdf_text), 'Non-English PDF content'
assert '/archive/' not in pdf_text
page = (DOCS/'whitepaper.mdx').read_text()
assert '<WhitepaperViewer />' in page and 'LaTeX' not in page and 'history' not in page.lower()
viewer = (ROOT/'src/components/whitepaper-viewer.tsx').read_text()
assert "withBasePath('/whitepaper.pdf')" in viewer and '.tex' not in viewer

manifest = json.loads((ROOT/'docs/research/2026-11-13/manifest.json').read_text())
research = (DOCS/'market-insights/market.mdx').read_text()
for source in manifest['sources']:
    assert hashlib.sha256((ROOT/source['snapshot']).read_bytes()).hexdigest() == source['sha256'], source['id']
    assert source['url'] in research, f'Missing source citation: {source["id"]}'
assert '46630' in research and 'drand' in research
assert not (ROOT/'src/app/analysis/market-2025').exists()
print(f'PASS: {len(current)} English documentation pages, current-only PDF viewer, valid links and research integrity.')
print(f'PASS: drand commitment and public recovery, 500-position cycle reserve conservation, current PDF, and {len(paths)} canonical AI inputs.')
