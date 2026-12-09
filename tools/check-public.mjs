// Before this repository is made public: no file it tracks may carry a path of the machine it was made on (a user's
// home or profile folder, on Windows, in WSL or on Linux and macOS) or an e-mail address other than the project's own,
// support@protojoint.ai, which a ROS 2 package gives as its maintainer's. Prints each hit with its file and line and
// exits 1 when there is one.
//   node tools/check-public.mjs
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const RULES = [
  ['a Windows profile folder', /\b[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s"'`]+/i],
  ['a Windows profile folder seen from WSL', /\/mnt\/[a-z]\/Users\/[^/\s"'`]+/i],
  ['a home folder', /(?:^|[\s"'`(=])\/(?:home|Users)\/[^/\s"'`]+/],
  ['an e-mail address', /[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}/],
];
const OWN = /(?<![\w.%+-])support@protojoint\.ai(?![\w-]|\.[A-Za-z])/g;   // the one address a file may give
const BINARY = /\.(stl|dae|obj|png|jpg|jpeg|webp|gif|mp4|h5|zip)$/i;
const files = execFileSync('git', ['-C', ROOT, 'ls-files', '-z'], { encoding: 'utf8' }).split('\0').filter(Boolean);
let hits = 0;
for (const f of files) {
  if (BINARY.test(f)) continue;
  const lines = fs.readFileSync(path.join(ROOT, f), 'utf8').split('\n');
  lines.forEach((line, i) => {
    const seen = line.replace(OWN, '');
    for (const [what, re] of RULES) if (re.test(seen)) { hits++; console.log(`${f}:${i + 1}: ${what}: ${line.trim().slice(0, 140)}`); }
  });
}
console.log(hits ? `${hits} line(s) to change before this goes public` : `${files.length} files checked: nothing that names the machine it was made on`);
process.exit(hits ? 1 : 0);
