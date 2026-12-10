// Key-free path: rule scoring is local, and no network request carries what the visitor typed.
// Run: node tests/test_nokey_no_exfil.js
const assert = require('assert');
const fs = require('fs');
const http = require('http');
const net = require('net');
const path = require('path');
const { spawn } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const SocScore = require(path.join(ROOT, 'web/score-rules.js'));
const SENTINEL = 'EVIDENCE-SENTINEL-nokey-9f3c2a';

function unit() {
  assert.strictEqual(SocScore.levelOf(SocScore.choiceToAnswers('none'), true), '—');
  assert.strictEqual(SocScore.levelOf(SocScore.choiceToAnswers('l1'), true), 'L1');
  assert.strictEqual(SocScore.levelOf(SocScore.choiceToAnswers('partial'), true), 'L1+');
  assert.strictEqual(SocScore.levelOf(SocScore.choiceToAnswers('l2'), true), 'L2');
  assert.strictEqual(SocScore.levelOf(SocScore.choiceToAnswers('l2'), false), 'L1+*');
  assert.strictEqual(SocScore.levelOf({ l1: 0.5, l2: 0 }, true), 'L1+');
  assert.strictEqual(SocScore.levelOf({ l1: null, l2: 1 }, true), null);
  const ex = SocScore.explainScore(SocScore.choiceToAnswers('partial'), true);
  assert.strictEqual(ex.level, 'L1+');
  assert.ok(ex.how.indexOf('Partially (0.5)') !== -1, ex.how);
  assert.ok(ex.how.indexOf('L1+') !== -1, ex.how);
  const html = fs.readFileSync(path.join(ROOT, 'web/index.html'), 'utf8');
  assert.ok(html.indexOf(SENTINEL) === -1, 'sentinel must not be baked into the page');
  assert.ok(html.indexOf('score-rules.js') !== -1, 'page loads score-rules.js');
  console.log('score rules: ok');
}

function freePort() {
  return new Promise((resolve, reject) => {
    const s = net.createServer();
    s.on('error', reject);
    s.listen(0, '127.0.0.1', () => {
      const p = s.address().port;
      s.close(() => resolve(p));
    });
  });
}

function startStatic(port) {
  const root = path.join(ROOT, 'web');
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
  const server = http.createServer((req, res) => {
    const u = decodeURIComponent((req.url || '/').split('?')[0]);
    let rel = u === '/' ? '/index.html' : u;
    if (rel.indexOf('..') !== -1) { res.writeHead(400); res.end(); return; }
    const file = path.join(root, rel);
    if (!file.startsWith(root)) { res.writeHead(400); res.end(); return; }
    fs.readFile(file, (err, buf) => {
      if (err) { res.writeHead(404); res.end('not found'); return; }
      res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' });
      res.end(buf);
    });
  });
  return new Promise((resolve) => server.listen(port, '127.0.0.1', () => resolve(server)));
}

function cdp(ws) {
  let id = 0;
  const pending = new Map();
  const listeners = [];
  ws.addEventListener('message', (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const p = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) p.reject(new Error(JSON.stringify(msg.error)));
      else p.resolve(msg.result || {});
    } else if (msg.method) listeners.forEach((fn) => fn(msg));
  });
  return {
    send(method, params) {
      const i = ++id;
      return new Promise((resolve, reject) => {
        pending.set(i, { resolve, reject });
        ws.send(JSON.stringify({ id: i, method, params: params || {} }));
      });
    },
    on(fn) { listeners.push(fn); }
  };
}

async function sleep(ms) { return new Promise((r) => setTimeout(r, ms)); }

async function browserPath() {
  const pageUrl = arguments[0];
  const requests = [];
  const chromeBin = process.env.CHROME || 'google-chrome';
  const debugPort = await freePort();
  const userDir = fs.mkdtempSync(path.join(require('os').tmpdir(), 'soc-nokey-'));
  const chrome = spawn(chromeBin, [
    '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
    '--no-first-run', '--disable-extensions', '--disable-background-networking',
    '--remote-debugging-port=' + debugPort,
    '--user-data-dir=' + userDir,
    'about:blank'
  ], { stdio: ['ignore', 'pipe', 'pipe'] });
  let stderr = '';
  chrome.stderr.on('data', (d) => { stderr += d.toString(); });
  let wsUrl = '';
  for (let i = 0; i < 50 && !wsUrl; i++) {
    const m = stderr.match(/DevTools listening on (ws:\/\/\S+)/);
    if (m) wsUrl = m[1];
    else await sleep(100);
  }
  if (!wsUrl) throw new Error('chrome did not open a DevTools port\n' + stderr.slice(-500));
  const listRes = await fetch('http://127.0.0.1:' + debugPort + '/json/list');
  const list = await listRes.json();
  const page = list.find((t) => t.type === 'page');
  if (!page) throw new Error('no chrome page target');
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { ws.addEventListener('open', resolve); ws.addEventListener('error', reject); });
  const client = cdp(ws);
  client.on((msg) => {
    if (msg.method === 'Network.requestWillBeSent') {
      const rq = msg.params.request || {};
      requests.push({ url: rq.url || '', postData: rq.postData || '', headers: JSON.stringify(rq.headers || {}) });
    }
  });
  await client.send('Network.enable');
  await client.send('Page.enable');
  await client.send('Page.navigate', { url: pageUrl });
  let ready = false;
  for (let i = 0; i < 40 && !ready; i++) {
    const r = await client.send('Runtime.evaluate', { expression: "document.querySelectorAll('.fs-dom').length", returnByValue: true });
    ready = r.result && r.result.value === 8;
    if (!ready) await sleep(150);
  }
  if (!ready) throw new Error('first-screen form did not render 8 domains');
  const expr = `(() => {
    const rows = document.querySelectorAll('.fs-dom');
    const choices = ['l2','partial','none','l1','l1','l1','partial','l2'];
    rows.forEach((row, i) => {
      row.querySelector('select').value = choices[i];
      if (i === 0) row.querySelector('input').value = ${JSON.stringify(SENTINEL)};
    });
    document.getElementById('first-pledge').checked = true;
    document.getElementById('first-score-btn').click();
    const result = document.getElementById('first-result');
    const how = document.getElementById('score-how');
    const text = result.innerText;
    const full = result.textContent;
    return {
      shown: !result.hidden && text.length > 40,
      hasSentinel: full.indexOf(${JSON.stringify(SENTINEL)}) !== -1,
      gapsFirst: result.innerHTML.indexOf('id="first-gaps"') < result.innerHTML.indexOf('id="score-how"') || (document.getElementById('first-gaps').compareDocumentPosition(how) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0,
      howCollapsed: !!how && !how.open && how.querySelector('summary').textContent.indexOf('How this score was computed') !== -1,
      hasHow: how.textContent.indexOf('Yes (1)') !== -1,
      hasL2: /\\bL2\\b/.test(text) && full.indexOf('D1') !== -1,
      search: location.search,
      href: location.href
    };
  })()`;
  const before = requests.length;
  const scored = await client.send('Runtime.evaluate', { expression: expr, returnByValue: true });
  await sleep(400);
  const value = scored.result && scored.result.value;
  if (!value) throw new Error('score click returned nothing: ' + JSON.stringify(scored));
  ws.close();
  chrome.kill('SIGKILL');
  return { value, requests, before };
}

async function main() {
  unit();
  const webPort = await freePort();
  const server = await startStatic(webPort);
  try {
    const pageUrl = 'http://127.0.0.1:' + webPort + '/index.html?nocount=1';
    const { value, requests } = await browserPath(pageUrl);
    assert.strictEqual(value.shown, true, 'key-free result is shown');
    assert.strictEqual(value.hasSentinel, true, 'result quotes the self-reported evidence');
    assert.strictEqual(value.gapsFirst, true, 'gap list comes before the score breakdown');
    assert.strictEqual(value.howCollapsed, true, 'score breakdown starts collapsed');
    assert.strictEqual(value.hasHow, true, 'collapsed breakdown still contains the arithmetic');
    assert.strictEqual(value.hasL2, true, 'pledged L2 evidence scores L2');
    assert.ok(value.search.indexOf(SENTINEL) === -1, 'sentinel must not be placed in the URL');
    const leaked = requests.filter((r) => (r.url + '\n' + r.postData + '\n' + r.headers).indexOf(SENTINEL) !== -1);
    assert.strictEqual(leaked.length, 0, 'network request carried user input: ' + JSON.stringify(leaked).slice(0, 500));
    const ai = requests.filter((r) => /chat\/completions|openrouter\.ai|api\.openai\.com/i.test(r.url));
    assert.strictEqual(ai.length, 0, 'key-free path called an AI provider: ' + ai.map((r) => r.url).join(' '));
    assert.ok(requests.some((r) => r.url.indexOf('/index.html') !== -1), 'the test observed real requests');
    console.log('nokey network: ' + requests.length + ' requests, none carried the typed evidence');
  } finally {
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
