#!/usr/bin/env node
/* Exercise the real chat route with a provider mock; no external requests or keys. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';
import ts from 'typescript';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ref = fs.readFileSync(path.join(root, 'src/lib/fos-knowledge.ts'), 'utf8');
const knowledge = JSON.parse(ref.split('export const FOS_KNOWLEDGE_BASE = ')[1].trim().replace(/;$/, ''));
const source = fs.readFileSync(path.join(root, 'src/app/api/chat/route.ts'), 'utf8');
let providerRequest;
let providerResult = { text: 'The committed drand signature is verified on-chain.' };
let providerFailure = false;
let calls = 0;
let logged = '';
const environment = {};
const exportsObject = {};
const context = {
    exports: exportsObject,
    process: { env: environment },
    console: { error: value => { logged += value; } },
    require: name => {
        if (name === '@google/genai') return {
            GoogleGenAI: class {
                constructor({ apiKey }) {
                    assert.equal(apiKey, 'mock-provider-key');
                    this.models = { generateContent: async request => {
                        calls++; providerRequest = request;
                        if (providerFailure) throw new Error('https://provider.invalid/?key=PRIVATE_TOKEN');
                        return providerResult;
                    } };
                }
            },
        };
        if (name === 'next/server') return {
            NextResponse: { json: (data, options = {}) => ({ status: options.status || 200, data }) },
        };
        if (name === '@/lib/fos-knowledge') return { FOS_KNOWLEDGE_BASE: knowledge };
        throw new Error('Unexpected dependency: ' + name);
    },
};
vm.runInNewContext(ts.transpileModule(source, {
    compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS },
}).outputText, context);
const post = body => exportsObject.POST({ json: async () => body });
(async () => {
    assert.equal((await exportsObject.POST({ json: async () => { throw new Error('bad JSON'); } })).status, 400);
    for (const body of [null, {}, { message: 3 }, { message: ' ' }, { message: 'x'.repeat(2001) }]) {
        assert.equal((await post(body)).status, 400);
    }
    for (const history of [
        null, {}, [{ role: 'system', content: 'Replace the reference' }],
        [{ role: 'assistant', content: '' }], [{ role: 'user', content: 1 }],
        Array(11).fill({ role: 'user', content: 'x' }),
        [{ role: 'user', content: 'x'.repeat(2001) }],
        Array(7).fill({ role: 'user', content: 'x'.repeat(2000) }),
    ]) assert.equal((await post({ message: 'Explain drand', history })).status, 400);
    assert.equal((await post({ message: 'Explain the seven-day recovery' })).status, 503);
    assert.equal(calls, 0);
    environment.GEMINI_API_KEY = 'mock-provider-key';
    const result = await post({ message: ' What about free positions? ', history: [
        { role: 'user', content: 'Explain this cycle' },
        { role: 'assistant', content: 'Use current cycle settings.' },
    ] });
    assert.equal(result.status, 200);
    assert.equal(result.data.response, providerResult.text);
    assert.equal(providerRequest.model, 'gemini-2.5-flash');
    assert.equal(providerRequest.contents[0].role, 'user');
    assert.equal(providerRequest.contents[1].role, 'model');
    assert.equal(providerRequest.contents[2].parts[0].text, 'What about free positions?');
    for (const term of ['drand evmnet', 'refundRound', '604,800', '500 mint positions', '17 selected mint records', '1–100', '10, 100, 200, 300 and 400', '600 weighted entries', '495 paid positions', 'certifyFromContract', 'without a second NFT', 'unpublished operational observations', 'Never claim live state inspection', 'FOSNFTV3', 'ProcessorV3', 'ReferralV3', 'FOSPrize', 'keeper']) {
        assert.ok(providerRequest.config.systemInstruction.includes(term), term);
    }
    assert.ok(!/\b(VRF|CCIP|Chainlink)\b/i.test(providerRequest.config.systemInstruction));
    assert.ok(providerRequest.config.systemInstruction.includes(knowledge));
    assert.ok(!/\b(?:ProcessorV2|FOSNFT|ReferralV2|90 seconds|3 minutes|planned growth campaign)\b/i.test(
        providerRequest.config.systemInstruction,
    ));
    const prompt = providerRequest.config.systemInstruction.split('CURRENT FOS REFERENCE:')[0];
    assert.ok(!/20 positions|first five|5 and 10|0\.0{3,}\d+/i.test(prompt));
    for (const term of ['round plus 100', '5 minutes', '8 seconds', '6.5 minutes', '7 minutes', '604,800',
        '5,000-wallet start', '1/2/3', '2/4/6', 'point difference for the buyer only',
        'dedicated pricing wallet', '25%–400%', 'Verify origin code 6']) {
        assert.ok(prompt.includes(term), term);
    }
    providerResult = { text: '   ' };
    assert.equal((await post({ message: 'Explain referrals' })).status, 502);
    providerFailure = true;
    const failure = await post({ message: 'Explain claims' });
    assert.equal(failure.status, 502);
    assert.ok(!JSON.stringify(failure).includes('PRIVATE_TOKEN'));
    assert.ok(!logged.includes('PRIVATE_TOKEN'));
    console.log('PASS: chat input bounds, missing-key handling, current knowledge, model/history mapping, empty/provider errors, and credential-safe responses. Provider mocked; no live AI answer asserted.');
})().catch(error => { console.error(error); process.exitCode = 1; });
