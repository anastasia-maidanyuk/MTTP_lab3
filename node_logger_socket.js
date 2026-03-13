
const net = require('net');

const port = parseInt(process.argv[2]) || 19876;

const server = net.createServer((conn) => {
  process.stderr.write('[Node Socket] Client connected.\n');
  let buffer = '';

  conn.on('data', (chunk) => {
    buffer += chunk.toString();
    let idx;
    while ((idx = buffer.indexOf('\n')) !== -1) {
      const line = buffer.slice(0, idx).trim();
      buffer = buffer.slice(idx + 1);
      if (!line) continue;
      try {
        const msg = JSON.parse(line);
        process.stderr.write(`[Node Socket] Received: ${msg.value}\n`);
        conn.write(JSON.stringify({ value: msg.value, logged: true }) + '\n');
      } catch (e) {
        conn.write(JSON.stringify({ error: 'parse_error' }) + '\n');
      }
    }
  });

  conn.on('end', () => process.stderr.write('[Node Socket] Client disconnected.\n'));
  conn.on('error', (e) => process.stderr.write(`[Node Socket] Error: ${e.message}\n`));
});

server.listen(port, '127.0.0.1', () => {
  process.stderr.write(`[Node Socket] Listening on 127.0.0.1:${port}\n`);
});

process.on('SIGTERM', () => server.close(() => process.exit(0)));