// Copy the pre-rendered entry.png to the output directory.
//
// The scoring machine is a minimal Node 22 image with no python and no
// network, and its /output is a mounted volume, so this program does
// nothing but copy: no python, no external programs, and it never
// removes the output directory (rmSync on a mount point throws EBUSY).
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SRC = fileURLToPath(new URL("./entry.png", import.meta.url));
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const DEST = join(OUT_DIR, "entry.png");
const MAX_BYTES = 1_048_576;

const srcSize = statSync(SRC).size;
if (srcSize > MAX_BYTES) {
  throw new Error(`entry.png too large: ${srcSize} bytes (max ${MAX_BYTES})`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);

const dstSize = statSync(DEST).size;
if (dstSize !== srcSize) {
  throw new Error(`copy mismatch: ${dstSize} bytes written, expected ${srcSize}`);
}
console.log(`wrote ${DEST} (${dstSize} bytes)`);
// The program runs twice and both runs must write the same bytes:
// copying the same file twice is byte-identical by construction.
