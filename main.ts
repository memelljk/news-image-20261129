import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);
// Fail loudly instead of shipping a truncated copy.
if (statSync(dst).size !== statSync(src).size) {
  throw new Error(`entry.png copy size mismatch: ${dst}`);
}
console.log(`wrote ${dst} (${statSync(dst).size} bytes)`);
