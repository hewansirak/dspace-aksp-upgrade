// Writes src/app/aksp/subjects.data.ts from the AKSP subject list (../config/aksp-subjects.xml).
// Run it again whenever that list changes:  node make-subjects.js
const fs = require('fs');
const xml = fs.readFileSync(`${__dirname}/../config/aksp-subjects.xml`, 'utf8');
const un = (s) => s.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&apos;/g, "'");
const groups = [];
for (const m of xml.matchAll(/<node id="(g\d+)" label="([^"]+)">([\s\S]*?)<\/isComposedBy>/g)) {
  groups.push({ id: m[1], label: un(m[2]), subjects: [...m[3].matchAll(/<node id="s\d+" label="([^"]+)"/g)].map((s) => un(s[1])) });
}
if (groups.length < 5) throw new Error('subject groups not found');
fs.writeFileSync(`${__dirname}/src/app/aksp/subjects.data.ts`,
  '// Made by make-subjects.js from config/aksp-subjects.xml. Do not edit by hand.\n' +
  `export const SUBJECT_GROUPS: { id: string; label: string; subjects: string[] }[] = ${JSON.stringify(groups, null, 2)};\n`);
console.log(groups.map((g) => `${g.id} ${g.subjects.length} ${g.label}`).join('\n'));
