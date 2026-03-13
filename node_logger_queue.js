
const readline = require('readline');

const rl = readline.createInterface({ input: process.stdin });

rl.on('line', (line) => {
  const num = parseInt(line.trim(), 10);
  if (isNaN(num)) return;

  process.stderr.write(`[Node Queue] Received: ${num}\n`);

  process.stdout.write(`${num}\n`);
});

rl.on('close', () => {
  process.stderr.write('[Node Queue] stdin closed, exiting.\n');
  process.exit(0);
});