// Small changes to DSpace's own files. Stops the build if DSpace changed and a line is no longer found.
const fs = require('fs');
const edit = (f, pairs) => {
  let t = fs.readFileSync(f, 'utf8');
  for (const [a, b] of pairs) {
    if (!t.includes(a)) throw new Error(`${f}: not found: ${a}`);
    t = t.replace(a, () => b);
  }
  fs.writeFileSync(f, t);
};
edit('src/app/app.menus.ts', [
  ["import { buildMenuStructure }", "import { AboutMenuProvider, HomeMenuProvider } from './aksp/links.menu';\nimport { buildMenuStructure }"],
  ['[MenuID.PUBLIC]: [\n    CommunityListMenuProvider,\n    BrowseMenuProvider,\n    StatisticsMenuProvider,',
    '[MenuID.PUBLIC]: [\n    HomeMenuProvider,\n    CommunityListMenuProvider,\n    BrowseMenuProvider,\n    AboutMenuProvider,\n    StatisticsMenuProvider,'],
]);
edit('src/app/info/info-routes.ts', [
  ["import { AccessibilitySettingsComponent }", "import { AboutComponent } from '../aksp/about.component';\nimport { AccessibilitySettingsComponent }"],
  ['export const ROUTES: Routes = [', `export const ROUTES: Routes = [
  {
    path: 'about',
    component: AboutComponent,
    resolve: { breadcrumb: i18nBreadcrumbResolver },
    data: { title: 'info.about.title', breadcrumbKey: 'info.about' },
  },`],
]);
// Texts
const f = 'src/assets/i18n/en.json5';
let t = fs.readFileSync(f, 'utf8');
const texts = {
  'repository.title': 'AKSP',
  'repository.title.prefix': 'AKSP :: ',
  'menu.section.browse_global': 'Browse',
  'menu.section.browse_global_communities_and_collections': 'Collections',
  'info.about.title': 'About',
  'info.about.breadcrumbs': 'About',
  'menu.header.image.logo': 'African Union',
  'search.form.scope.all': 'All of AKSP',
  'nav.browse.header': 'All of AKSP',
  'home.top-level-communities.head': 'Collections',
  'browse.comcol.by.aksp-subjects': 'By Subject List',
  'browse.metadata.aksp-subjects': 'Subject List',
  'browse.metadata.aksp-subjects.breadcrumbs': 'Browse by Subject List',
  'browse.metadata.aksp-subjects.tree.description': 'Select a subject to add as search filter',
  'menu.section.browse_global_by_aksp-subjects': 'By Subject List',
  'vocabulary-treeview.tree.description.aksp-subjects': 'AKSP Subjects',
};
for (const [k, v] of Object.entries(texts)) {
  const line = new RegExp(`^  "${k.replace(/\./g, '\\.')}": .*$`, 'm');
  const now = `  ${JSON.stringify(k)}: ${JSON.stringify(v)},`;
  t = line.test(t) ? t.replace(line, now) : t.replace('{', `{\n${now}`);
}
// "DSpace" in the texts visitors and staff see
t = t.replace(/^(  "(?:login|mydspace|nav|info\.feedback|register-page|error-page)[^"]*": )(".*")/gm,
  (m, k, v) => k + v.replace(/MyDSpace/g, 'My AKSP').replace(/DSpace/g, 'AKSP'));
fs.writeFileSync(f, t);
