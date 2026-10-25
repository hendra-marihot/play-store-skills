#!/usr/bin/env node
// Stand-in for Chrome in record.mjs tests. Serves the CDP discovery endpoint on the
// --remote-debugging-port it is given and a minimal WebSocket that answers every CDP call,
// except the methods named in $FAKE_CHROME_HANG (comma-separated), which it never answers.
// Runtime.evaluate of an expression containing $FAKE_CHROME_THROW answers with exceptionDetails,
// the way Chrome reports a throw inside the page.
import { createServer } from 'node:http';
import { createHash } from 'node:crypto';

const port = Number((process.argv.find(a => a.startsWith('--remote-debugging-port=')) || '=0').split('=')[1]);
const hang = new Set((process.env.FAKE_CHROME_HANG || '').split(',').filter(Boolean));
const throwOn = process.env.FAKE_CHROME_THROW || null;
const DURATION_S = 0.1;   // 3 frames at 30 fps
const values = { 'typeof window.seekTo === "function"': true, 'window.promoDuration()': DURATION_S };

const server = createServer((_req, res) => {
  res.setHeader('content-type', 'application/json');
  res.end(JSON.stringify([{ type: 'page', webSocketDebuggerUrl: `ws://127.0.0.1:${port}/devtools/page/1` }]));
});
server.on('upgrade', (req, socket) => {
  const accept = createHash('sha1').update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  socket.write(['HTTP/1.1 101 Switching Protocols', 'Upgrade: websocket', 'Connection: Upgrade', `Sec-WebSocket-Accept: ${accept}`, '', ''].join('\r\n'));
  let buf = Buffer.alloc(0);
  socket.on('data', chunk => {
    buf = Buffer.concat([buf, chunk]);
    for (;;) {
      const frame = readFrame(buf); if (!frame) return;
      buf = buf.subarray(frame.size);
      if (frame.opcode === 8) { socket.end(); return; }
      if (frame.opcode !== 1) continue;
      const m = JSON.parse(frame.payload.toString());
      if (hang.has(m.method)) continue;
      let result = {};
      if (m.method === 'Runtime.evaluate') {
        const expr = m.params.expression;
        result = throwOn && expr.includes(throwOn)
          ? { result: { type: 'object', subtype: 'error', className: 'TypeError' },
              exceptionDetails: { text: 'Uncaught', exception: { description: `TypeError: scene is undefined (in ${throwOn})` } } }
          : { result: { value: values[expr] ?? 1 } };
      }
      if (m.method === 'Page.captureScreenshot') result = { data: Buffer.from('not a png').toString('base64') };
      socket.write(writeFrame(JSON.stringify({ id: m.id, result })));
    }
  });
  socket.on('error', () => {});
});
server.listen(port, '127.0.0.1');

// Client frames are masked (RFC 6455 §5.3). Payloads here stay under 64 KiB.
function readFrame(b) {
  if (b.length < 2) return null;
  const opcode = b[0] & 0x0f; let len = b[1] & 0x7f; let off = 2;
  if (len === 126) { if (b.length < 4) return null; len = b.readUInt16BE(2); off = 4; }
  else if (len === 127) { if (b.length < 10) return null; len = Number(b.readBigUInt64BE(2)); off = 10; }
  const mask = (b[1] & 0x80) ? b.subarray(off, off + 4) : null; if (mask) off += 4;
  if (b.length < off + len) return null;
  const payload = Buffer.from(b.subarray(off, off + len));
  if (mask) for (let i = 0; i < payload.length; i++) payload[i] ^= mask[i % 4];
  return { opcode, payload, size: off + len };
}
function writeFrame(text) {
  const p = Buffer.from(text);
  const head = p.length < 126 ? Buffer.from([0x81, p.length]) : Buffer.from([0x81, 126, p.length >> 8, p.length & 0xff]);
  return Buffer.concat([head, p]);
}
