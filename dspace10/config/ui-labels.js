// Adds the names of our own filters and browse lists to the interface texts before it starts.
const fs = require('fs');
const filters = { country: 'Member State', region: 'Region', doctype: 'Type', language: 'Language' };
const browse = { country: 'Member State', doctype: 'Type' };
const add = {};
for (const [k, v] of Object.entries(filters)) {
  add[`search.filters.filter.${k}.head`] = v;
  add[`search.filters.filter.${k}.placeholder`] = v;
  add[`search.filters.filter.${k}.label`] = 'Search ' + v.toLowerCase();
  add[`search.filters.applied.f.${k}`] = v;
}
for (const [k, v] of Object.entries(browse)) {
  add[`browse.comcol.by.${k}`] = 'By ' + v;
  add[`browse.metadata.${k}`] = v;
  add[`browse.metadata.${k}.breadcrumbs`] = 'Browse by ' + v;
  add[`menu.section.browse_global_by_${k}`] = 'By ' + v;
}
// The file names carry a hash, so browsers keep old copies for a week.
// Changed files therefore get a new hash, here and wherever they are referenced.
const path = '/app/dist/browser';
const hash = t => require('crypto').createHash('md5').update(t).digest('hex');
const renamed = {};
for (const side of ['browser', 'server']) {
  const d = `/app/dist/${side}/assets/i18n`;
  for (const f of fs.readdirSync(d)) {
    const m = f.match(/\.([0-9a-f]{32})\.json$/);
    if (!m) continue;
    const j = JSON.parse(fs.readFileSync(`${d}/${f}`, 'utf8'));
    if (Object.keys(add).every(k => j[k])) continue;
    for (const k in add) if (!j[k]) j[k] = add[k];
    const text = JSON.stringify(j);
    renamed[m[1]] = hash(text);
    fs.writeFileSync(`${d}/${f.replace(m[1], renamed[m[1]])}`, text);
    for (const e of ['', '.br', '.gz']) if (fs.existsSync(`${d}/${f}${e}`)) fs.unlinkSync(`${d}/${f}${e}`);
  }
}
if (Object.keys(renamed).length) {
  const swap = t => Object.entries(renamed).reduce((x, [a, b]) => x.split(a).join(b), t);
  fs.writeFileSync('/app/dist/server/main.js', swap(fs.readFileSync('/app/dist/server/main.js', 'utf8')));
  const old = fs.readdirSync(path).find(f => /^main\.[0-9a-f]+\.js$/.test(f));
  const js = swap(fs.readFileSync(`${path}/${old}`, 'utf8'));
  const now = `main.${hash(js).slice(0, 16)}.js`;
  fs.writeFileSync(`${path}/${now}`, js);
  for (const e of ['', '.br', '.gz']) if (fs.existsSync(`${path}/${old}${e}`)) fs.unlinkSync(`${path}/${old}${e}`);
  for (const f of [`${path}/index.html`, '/app/dist/server/index.html', '/app/dist/server/index.server.html']) {
    if (fs.existsSync(f)) fs.writeFileSync(f, swap(fs.readFileSync(f, 'utf8')).split(old).join(now));
  }
  for (const e of ['.br', '.gz']) if (fs.existsSync(`${path}/index.html${e}`)) fs.unlinkSync(`${path}/index.html${e}`);
}
console.log('AKSP labels ready');
