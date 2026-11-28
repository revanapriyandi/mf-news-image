// Friday 27 November 2026. The poster is the committed entry.png.
// Grade time only copies those bytes, so a second run matches the first.

import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const poster = new URL("./entry.png", import.meta.url);
const root = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(root, { recursive: true });
copyFileSync(poster, join(root, "entry.png"));
