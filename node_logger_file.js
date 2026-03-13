
const fs = require('fs');

const filePath = process.argv[2];
if (!filePath) {
  process.stderr.write('Usage: node node_logger_file.js <file_path>\n');
  process.exit(1);
}

process.stderr.write(`[Node File] Watching: ${filePath}\n`);

function readBuf() {
  return fs.readFileSync(filePath);
}

function writeBuf(buf) {
  const fd = fs.openSync(filePath, 'r+');
  fs.writeSync(fd, buf, 0, buf.length, 0);
  fs.fsyncSync(fd);
  fs.closeSync(fd);
}

function poll() {
  let buf;
  try { buf = readBuf(); } catch(e) { setImmediate(poll); return; }

  const status = buf[0];

  if (status === 255) {
    process.stderr.write('[Node File] Exit signal.\n');
    process.exit(0);
  }

  if (status === 1) {
    const lo = buf.readUInt32LE(1);
    const hi = buf.readUInt32LE(5);
    const value = hi * 0x100000000 + lo;

    process.stderr.write(`[Node File] Received: ${value}\n`);

    const out = Buffer.alloc(16, 0);
    out[0] = 2;
    buf.copy(out, 1, 1, 9);
    writeBuf(out);
  }

  setImmediate(poll);
}

poll();