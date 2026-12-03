// Entrypoint for the news-image-20261203 entry (Node 22, standard library only).
//
// The day's picture is entry.png beside this file: build_image.py drew it
// from the researched stories of Thursday 3 December 2026. This program
// checks that file against the gate's limits (a whole PNG, at most 1 MiB
// and 1024 by 1024 pixels) and copies it untouched to the grader's output
// folder: /output in the container, or $MAKEFUN_OUTPUT_DIR elsewhere.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_BYTES = 1024 * 1024; // the gate's 1 MiB cap
const MAX_SIDE = 1024; // pixels, either way

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const destPath = join(outDir, 'entry.png');

const png = readFileSync(sourcePath);

// A PNG opens with an 8-byte signature; its first chunk is IHDR, whose
// payload begins with width and height as big-endian u32s.
const MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (png.length < 24 || !png.subarray(0, 8).equals(MAGIC)) {
  throw new Error('entry.png: missing PNG signature');
}
if (png.toString('ascii', 12, 16) !== 'IHDR') {
  throw new Error('entry.png: first chunk is not IHDR');
}
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);

// The gate also wants a whole image: every chunk present with its checksum,
// ending in IEND. Walk the chunks and verify each CRC32 (PNG's polynomial).
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();
function crc32(buf: Buffer, start: number, end: number): number {
  let crc = 0xffffffff;
  for (let i = start; i < end; i++) {
    crc = CRC_TABLE[(crc ^ buf[i]!) & 0xff]! ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}
let at = 8;
let sawIend = false;
while (at + 8 <= png.length) {
  const len = png.readUInt32BE(at);
  const type = png.toString('ascii', at + 4, at + 8);
  const crcAt = at + 8 + len;
  if (crcAt + 4 > png.length) throw new Error(`entry.png: chunk ${type} runs past the file`);
  if (crc32(png, at + 4, crcAt) !== png.readUInt32BE(crcAt)) {
    throw new Error(`entry.png: chunk ${type} has a bad checksum`);
  }
  at = crcAt + 4;
  if (type === 'IEND') {
    sawIend = true;
    break;
  }
}
if (!sawIend) throw new Error('entry.png: no IEND chunk, the picture is not whole');

const problems: string[] = [];
if (png.length > MAX_BYTES) problems.push(`${png.length} bytes is over the 1 MiB cap`);
if (width < 1 || height < 1) problems.push(`size ${width}x${height} is not a picture`);
if (width > MAX_SIDE || height > MAX_SIDE) {
  problems.push(`size ${width}x${height} is over the ${MAX_SIDE}x${MAX_SIDE} cap`);
}
if (problems.length > 0) {
  throw new Error(`entry.png fails the gate limits: ${problems.join('; ')}`);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(destPath, png);
console.log(`entry.png: ${png.length} bytes, ${width}x${height} -> ${destPath}`);
