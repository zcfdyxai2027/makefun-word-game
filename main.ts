// LETTER REACTOR - entry point (Node 22, erasable TypeScript, stdlib only).
// Copies game/ and screenshots/ into the output directory, builds the make.fun
// dossier with the vendored library, writes <out>/dossier.json, verifies it is
// byte-for-byte reproducible, and exits 0.

import { buildDossier } from './vendor/makefun-game.ts';
import { mkdirSync, cpSync, writeFileSync, readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, resolve } from 'node:path';

const CAPS = {
  text_max_bytes: 163840,
  screenshots: { max: 4, max_bytes: 262144 },
  game_max_files: 993,
  game_max_bytes: 50331648,
};

function getOutDir(): string {
  const argv = process.argv.slice(2);
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--output' && argv[i + 1]) return resolve(argv[i + 1]);
    if (argv[i].startsWith('--output=')) return resolve(argv[i].slice(9));
  }
  if (process.env.MAKEFUN_OUTPUT_DIR) return resolve(process.env.MAKEFUN_OUTPUT_DIR);
  return '/output';
}

function dirBytes(dir: string): number {
  let total = 0;
  for (const e of readdirSync(dir, { withFileTypes: true })) {
    const p = join(dir, e.name);
    if (e.isDirectory()) total += dirBytes(p);
    else total += statSync(p).size;
  }
  return total;
}

function main(): void {
  const root = (import.meta as unknown as { dirname?: string }).dirname || process.cwd();
  const out = getOutDir();
  const gameSrc = join(root, 'game');
  const shotsSrc = join(root, 'screenshots');

  if (!existsSync(gameSrc)) { console.error('main: no game/ directory at ' + gameSrc); process.exit(1); }
  if (!existsSync(shotsSrc)) { console.error('main: no screenshots/ directory at ' + shotsSrc); process.exit(1); }

  const gameBytes = dirBytes(gameSrc);
  console.log('game/ source: ' + gameBytes + ' bytes');

  mkdirSync(out, { recursive: true });
  cpSync(gameSrc, join(out, 'game'), { recursive: true });
  cpSync(shotsSrc, join(out, 'screenshots'), { recursive: true });

  const dossier = buildDossier(out, CAPS);
  const dossierPath = join(out, 'dossier.json');
  writeFileSync(dossierPath, dossier);

  // Reproducibility check: rebuilding must yield identical bytes.
  const again = buildDossier(out, CAPS);
  const written = readFileSync(dossierPath);
  if (!written.equals(Buffer.from(again))) {
    console.error('main: dossier.json is not deterministic'); process.exit(1);
  }

  const doc = JSON.parse(written.toString('utf8')) as { schema?: string; images?: { name: string; sha256: string }[]; text?: string };
  if (doc.schema !== 'makefun/dossier/v1') { console.error('main: bad dossier schema'); process.exit(1); }
  if (!Array.isArray(doc.images) || doc.images.length < 3) { console.error('main: missing screenshots'); process.exit(1); }

  // Every screenshot must be present with a matching SHA-256.
  for (const img of doc.images!) {
    const p = join(out, 'screenshots', img.name);
    if (!existsSync(p)) { console.error('main: missing screenshot ' + img.name); process.exit(1); }
    const sha = createHash('sha256').update(readFileSync(p)).digest('hex');
    if (sha !== img.sha256) { console.error('main: sha256 mismatch for ' + img.name); process.exit(1); }
  }

  // The dossier text must carry every source whole: a cut marker means source
  // was left out, which costs thinking reproduction.
  const text = doc.text || '';
  if (text.indexOf('[Cut at ') !== -1) {
    console.error('main: dossier text was truncated (source over the cap)'); process.exit(1);
  }

  console.log('dossier.json ' + written.length + ' bytes; ' + doc.images!.length + ' images; ' + text.length + ' text chars; no truncation');
}

try {
  main();
  process.exit(0);
} catch (e) {
  console.error('main: ' + (e as Error).message);
  process.exit(1);
}
