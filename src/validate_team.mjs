#!/usr/bin/env node
// Direct Showdown team validation as guest: |/utm <packed> + |/vtm <format>.
// stdin JSON {packed, format, ws}; stdout JSON {valid, format, message, reasons}.
let input = '';
process.stdin.on('data', d => input += d);
process.stdin.on('end', () => {
  const { packed, format, ws: url } = JSON.parse(input);
  const ws = new WebSocket(url || 'wss://sim3.psim.us/showdown/websocket');
  const done = obj => { console.log(JSON.stringify(obj)); try { ws.close(); } catch {} process.exit(0); };
  const timer = setTimeout(() => done({ valid: false, format, reasons: ['Validation timed out.'] }), 20000);
  ws.onmessage = e => {
    const data = String(e.data);
    if (data.includes('|challstr|')) {
      ws.send('|/utm ' + packed);
      setTimeout(() => ws.send('|/vtm ' + format), 400);
    }
    for (const line of data.split('\n')) {
      if (line.startsWith('|popup|')) {
        clearTimeout(timer);
        const msg = line.slice(7).replace(/\|\|/g, '\n');
        const valid = /is valid/i.test(msg);
        const reasons = msg.split('\n').map(s => s.replace(/^-\s*/, '').trim())
          .filter(s => s && !/rejected|is valid/i.test(s));
        done({ valid, format, message: msg.trim(), reasons });
      }
    }
  };
  ws.onerror = () => { clearTimeout(timer); done({ valid: false, format, reasons: ['Could not reach the Showdown server.'] }); };
});
