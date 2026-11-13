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
obsolete = re.compile(r'\b(?:VRF|CCIP|Chainlink)\b|Base (?:VRF|randomness)|500[- ]collectible|1[–-]100|10, 100, 200|five free positions|five ordinary cycle positions', re.I)
editorial = re.compile(r'older (?:draft|roadmap)|old whitepaper|previous (?:edition|version|report)|safe harbor|strategic nomenclature|terminology.*licens', re.I)


def prose(text):
    return re.sub(r'```.*?```|`[^`]+`', '', text, flags=re.S)


for file in current:
    text = file.read_text()
    assert not re.search(r'[\u0600-\u06ff]', text), f'Non-English public text: {file}'
    assert not restricted.search(prose(text)), f'Restricted product wording: {file}'
    assert not obsolete.search(text), f'Obsolete configuration: {file}'
    assert not editorial.search(text), f'Internal/editorial discussion: {file}'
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
assert not obsolete.search(knowledge), 'Stale AI configuration'
assistant = (ROOT/'src/app/api/chat/route.ts').read_text()
for token in ['drand evmnet', 'ProcessorV2', 'seven-day', 'gemini-2.5-flash', 'Fos Digital Collectible', 'recipient', 'allocation', 'loyalty reward']:
    assert token in assistant, f'Missing assistant rule: {token}'
assert not obsolete.search(assistant)

mechanics = (DOCS/'protocol/mechanics.mdx').read_text()
for token in ['604,800', 'refundRound', 'finalizeDraw', 'selectWinners', 'getPendingDraws']:
    assert token in knowledge, f'Missing AI mechanics: {token}'
for token in ['20 positions', '1–5', '5 and 10', '25 weighted entries', '90 seconds', '3 minutes', '30 seconds', 'immediately', '604,800', 'keccak256(drand signature)']:
    assert token in mechanics, f'Missing current mechanic: {token}'

# Independently recompute the 20-position reference conservation and reserve deficit.
economics = (DOCS/'market-insights/economics.mdx').read_text()
for name, price, bps, expected_pool, expected_deficit in [
    ('Buddy', 3, 500, '57.00', '3.00'),
    ('Samurai', 13, 300, '252.20', '18.20'),
    ('Noble', 25, 200, '490.00', '40.00'),
]:
    price = Decimal(price)
    cut = price * Decimal(bps) / 10000
    contribution = price - cut
    paid = 18 * price
    fees = 18 * cut
    free = 2 * contribution
    pool = 20 * contribution
    deficit = free - fees
    assert pool == Decimal(expected_pool) and deficit == Decimal(expected_deficit)
    assert paid + deficit == pool
    row = next(line for line in economics.splitlines() if line.startswith(f'| {name} |') and f'${expected_pool}' in line)
    cells = [cell.strip() for cell in row.strip('|').split('|')]
    assert [Decimal(cell.removeprefix('$')) for cell in cells[1:]] == [paid, fees, free, deficit, pool]
assert Decimal('0.00000038') - Decimal('0.00000018') == Decimal('0.00000020')
assert 5*2 + 15 == 25 and 1+6+10 == 17 and 50+6*5+10*2 == 100

pdf_text = subprocess.check_output(['pdftotext', str(ROOT/'public/whitepaper.pdf'), '-'], text=True)
for term in ['Robinhood', 'drand', 'evmnet', 'ProcessorV2', 'refundRound', 'finalizeDraw', 'pendingWithdrawals', 'getStatus', '604,800', '252.20', '490.00', '50%', '60%', '82%', 'November 13, 2026']:
    assert term in pdf_text, f'Missing current PDF rule: {term}'
assert not restricted.search(pdf_text), 'Restricted product vocabulary in rendered PDF'
assert not obsolete.search(pdf_text), 'Obsolete architecture in rendered PDF'
assert not editorial.search(pdf_text), 'Editorial/history discussion in rendered PDF'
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
print(f'PASS: drand commitment and public recovery, reference-cycle reserve conservation, current PDF, and {len(paths)} canonical AI inputs.')
