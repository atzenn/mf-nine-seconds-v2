// A working entry for a make.fun video-on-X bounty (Node 22, standard library only): it reads POST.json from
// MAKEFUN_BOT_DIR, copies it to MAKEFUN_OUTPUT_DIR, then validates the url inside. That is all the program
// has to do. Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR stand in for /bot and
// /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

const postPath = join(BOT_DIR, 'POST.json');
let post: { url?: string };
try {
  post = JSON.parse(readFileSync(postPath, 'utf8'));
} catch (err) {
  console.error(`Không đọc được POST.json tại ${postPath}: ${(err as Error).message}`);
  process.exit(1);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(postPath, join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(`Không sao chép POST.json sang ${OUTPUT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}

const url = String(post.url ?? '');
const re = /^https?:\/\/(x\.com|twitter\.com)\/[^/]+\/status\/[0-9]+$/;
if (!re.test(url)) {
  console.error(`URL không hợp lệ: "${url}". Phải bắt đầu bằng https://x.com/ hoặc https://twitter.com/, rồi <tên-tài-khoản>/status/<số-chữ> (chỉ chữ số sau /status/).`);
  process.exit(1);
}
