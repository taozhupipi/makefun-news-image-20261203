/* Ship the finished picture to the scorer's output directory.
 *
 * The grading box is a bare Node 22 image: no network access, no
 * Python, and the output folder arrives as a mounted volume. Copying
 * the pre-rendered PNG is the whole job here. The program never
 * empties or deletes that folder, and never shells out to anything.
 */
import { cpSync, mkdirSync, statSync } from "node:fs";
import { join as joinPath } from "node:path";

const ONE_MIB = 1024 * 1024;
const picture = new URL("./entry.png", import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const target = joinPath(outDir, "entry.png");

const bytes = statSync(picture).size;
if (bytes <= 0 || bytes > ONE_MIB) {
  throw new Error(`entry.png is ${bytes} bytes; the limit is ${ONE_MIB}`);
}

mkdirSync(outDir, { recursive: true });
cpSync(picture, target);

if (statSync(target).size !== bytes) {
  throw new Error("the copied entry.png does not match the original");
}
console.log(`entry.png (${bytes} bytes) -> ${target}`);

/* Copying the same file twice is byte-identical by construction, so the
 * scorer's two runs write the same bytes. */
