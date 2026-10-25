// Regression tests for record.mjs (issue #5, PR #10 review): a CDP call that never answers must
// fail the run within RECORD_TIMEOUT_MS and name the frame, a throw inside the page must fail the
// run instead of recording stale frames, and no Chrome may be left behind. tests/fake-chrome.mjs
// stands in for Chrome.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const RECORD = join(here, '..', 'skills', 'app-launch-kit', 'scripts', 'record.mjs');
const FAKE_CHROME = join(here, 'fake-chrome.mjs');
const TIMEOUT_MS = 400;

async function record(env) {
  const dir = await mkdtemp(join(tmpdir(), 'record-test-'));
  const outDir = join(dir, 'frames');
  const result = await new Promise(resolve => {
    let stdout = '', stderr = '';
    const started = Date.now();
    const p = spawn(process.execPath, [RECORD, join(dir, 'promo.html'), outDir, '30'], {
      env: { ...process.env, CHROME: FAKE_CHROME, RECORD_TIMEOUT_MS: String(TIMEOUT_MS), ...env },
    });
    p.stdout.on('data', d => { stdout += d; });
    p.stderr.on('data', d => { stderr += d; });
    p.on('close', code => resolve({ code, stdout, stderr, ms: Date.now() - started, pid: p.pid }));
  });
  result.frames = await readdir(outDir).then(f => f.filter(n => n.endsWith('.png')), () => []);
  await rm(dir, { recursive: true, force: true });
  return result;
}

const portOf = pid => 9222 + (pid % 500);   // same derivation as record.mjs
async function portClosed(port) {
  for (let i = 0; i < 20; i++) {
    try { await fetch(`http://127.0.0.1:${port}/json`); } catch { return true; }
    await new Promise(r => setTimeout(r, 100));
  }
  return false;
}

test('records every frame when Chrome answers', async () => {
  const r = await record({});
  assert.equal(r.code, 0, r.stderr);
  assert.match(r.stdout, /wrote 3 frames/);
  assert.equal(r.frames.length, 3);
});

test('a screenshot that never arrives fails the run within the timeout and names the frame', async () => {
  const r = await record({ FAKE_CHROME_HANG: 'Page.captureScreenshot' });
  assert.equal(r.code, 1);
  assert.match(r.stderr, /frame 0\/3: Page\.captureScreenshot did not answer within 400 ms/);
  assert.equal(r.frames.length, 0);
  assert.ok(await portClosed(portOf(r.pid)), 'fake Chrome was left running');
});

test('a setup call that never arrives fails the same way', async () => {
  const r = await record({ FAKE_CHROME_HANG: 'Page.enable' });
  assert.equal(r.code, 1);
  assert.match(r.stderr, /Page\.enable did not answer within 400 ms/);
  assert.ok(await portClosed(portOf(r.pid)), 'fake Chrome was left running');
});

test('a throw inside window.seekTo fails the run with the page error instead of recording stale frames', async () => {
  const r = await record({ FAKE_CHROME_THROW: 'window.seekTo(' });   // the call, not the typeof readiness check
  assert.equal(r.code, 1);
  assert.match(r.stderr, /frame 0\/3: page threw in window\.seekTo\(0\.0000\): TypeError: scene is undefined/);
  assert.equal(r.frames.length, 0);
  assert.ok(await portClosed(portOf(r.pid)), 'fake Chrome was left running');
});

test('a throw inside window.promoDuration reports the page error, not a TypeError on toFixed', async () => {
  const r = await record({ FAKE_CHROME_THROW: 'promoDuration' });
  assert.equal(r.code, 1);
  assert.match(r.stderr, /page threw in window\.promoDuration\(\): TypeError: scene is undefined/);
  assert.doesNotMatch(r.stderr, /toFixed/);
  assert.ok(await portClosed(portOf(r.pid)), 'fake Chrome was left running');
});
