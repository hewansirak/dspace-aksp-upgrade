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
  ["import { buildMenuStructure }", "import { AboutMenuProvider, ContributorsMenuProvider, FaqMenuProvider, HomeMenuProvider } from './aksp/links.menu';\nimport { buildMenuStructure }"],
  ['[MenuID.PUBLIC]: [\n    CommunityListMenuProvider,\n    BrowseMenuProvider,\n    StatisticsMenuProvider,',
    '[MenuID.PUBLIC]: [\n    HomeMenuProvider,\n    CommunityListMenuProvider,\n    BrowseMenuProvider,\n    AboutMenuProvider,\n    ContributorsMenuProvider,\n    FaqMenuProvider,'],
  // No Statistics page on AKSP
  ["import { StatisticsMenuProvider } from './shared/menu/providers/statistics.menu';\n", ''],
]);
edit('src/app/app-routes.ts', [
  [`        path: 'statistics',
        loadChildren: () => import('./statistics-page/statistics-page-routes')
          .then((m) => m.ROUTES),
        canActivate: [endUserAgreementCurrentUserGuard],`,
  `        path: 'statistics',
        redirectTo: '/home',
        pathMatch: 'prefix',`],
  // "By Subject" opens the subject guide (themes that open to their subjects) instead of one long flat list
  [`      {
        path: 'browse',
        loadChildren:`,
  `      {
        path: 'browse/subject',
        redirectTo: '/info/subjects',
        pathMatch: 'full',
      },
      {
        path: 'browse',
        loadChildren:`],
]);
// Alphabetical browse (member state, author, title, type): an A to Z bar above the "first few letters" box
edit('src/app/shared/starts-with/text/starts-with-text.component.html', [
  ['<form class="w-100" [formGroup]="formData" (ngSubmit)="submitForm(formData.value)">',
    `<nav class="aksp-az" [attr.aria-label]="'aksp.az.label' | translate">
  <button type="button" class="aksp-az__all" [class.active]="!getStartsWith()" [attr.aria-pressed]="!getStartsWith()"
          (click)="startsWith = '-1'; setStartsWithParam()">{{ 'aksp.az.all' | translate }}</button>
  @for (l of letters; track l) {
    <button type="button" [class.active]="getStartsWith().toUpperCase() === l" [attr.aria-pressed]="getStartsWith().toUpperCase() === l"
            (click)="startsWith = l; setStartsWithParam()">{{ l }}</button>
  }
  <button type="button" [class.active]="getStartsWith() === '0'" [attr.aria-pressed]="getStartsWith() === '0'"
          (click)="startsWith = '0'; setStartsWithParam()">0-9</button>
</nav>
<form class="w-100" [formGroup]="formData" (ngSubmit)="submitForm(formData.value)">`],
]);
edit('src/app/shared/starts-with/text/starts-with-text.component.ts', [
  ['export class StartsWithTextComponent extends StartsWithAbstractComponent {',
    "export class StartsWithTextComponent extends StartsWithAbstractComponent {\n\n  letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');"],
]);
edit('src/app/info/info-routes.ts', [
  ["import { AccessibilitySettingsComponent }", "import { AboutComponent, ContributorsComponent, FaqComponent } from '../aksp/about.component';\nimport { SubjectsComponent } from '../aksp/subjects.component';\nimport { AccessibilitySettingsComponent }"],
  ['export const ROUTES: Routes = [', `export const ROUTES: Routes = [
  {
    path: 'about',
    component: AboutComponent,
    resolve: { breadcrumb: i18nBreadcrumbResolver },
    data: { title: 'info.about.title', breadcrumbKey: 'info.about' },
  },
  {
    path: 'contributors',
    component: ContributorsComponent,
    resolve: { breadcrumb: i18nBreadcrumbResolver },
    data: { title: 'contrib.title', breadcrumbKey: 'contrib' },
  },
  {
    path: 'faq',
    component: FaqComponent,
    resolve: { breadcrumb: i18nBreadcrumbResolver },
    data: { title: 'faq.title', breadcrumbKey: 'faq' },
  },
  {
    path: 'subjects',
    component: SubjectsComponent,
    resolve: { breadcrumb: i18nBreadcrumbResolver },
    data: { title: 'aksp.subjects.title', breadcrumbKey: 'aksp.subjects' },
  },`],
]);
// Record page: records linked from partners show where the document is (source page, PDF, other languages)
edit('src/app/item-page/simple/item-types/untyped-item/untyped-item.component.html', [
  [`    <ds-item-page-uri-field [item]="object"
      [fields]="['dc.identifier.uri']"`,
  `    <ds-item-page-uri-field [item]="object" [fields]="['dc.source.uri']" [label]="'aksp.item.source'"></ds-item-page-uri-field>
    <ds-item-page-uri-field [item]="object" [fields]="['dc.relation.uri']" [label]="'aksp.item.fulltext'"></ds-item-page-uri-field>
    <ds-item-page-uri-field [item]="object" [fields]="['dc.relation.hasversion']" [label]="'aksp.item.versions'"></ds-item-page-uri-field>
    <ds-item-page-uri-field [item]="object"
      [fields]="['dc.identifier.uri']"`],
]);
// No cover: thumbnails carry the record's type so the stylesheet can show a matching icon
for (const [f, v, n] of [
  ['src/app/shared/object-list/search-result-list-element/item-search-result/item-types/item/item-search-result-list-element.component.html', 'dso', 2],
  ['src/app/shared/object-grid/search-result-grid-element/item-search-result/item/item-search-result-grid-element.component.html', 'dso', 2],
  ['src/app/item-page/simple/item-types/untyped-item/untyped-item.component.html', 'object', 1],
]) {
  const a = `<ds-thumbnail [thumbnail]="${v}?.thumbnail | async"`;
  const t = fs.readFileSync(f, 'utf8');
  if (t.split(a).length !== n + 1) throw new Error(`${f}: expected ${n} of: ${a}`);
  fs.writeFileSync(f, t.split(a).join(`<ds-thumbnail [attr.data-type]="${v}?.firstMetadataValue('dc.type')" [thumbnail]="${v}?.thumbnail | async"`));
}
// Language switch: show the current language by name, not only a globe, so readers find it
edit('src/app/shared/lang-switch/lang-switch.component.html', [
  ['<i class="fas fa-globe-asia fa-lg fa-fw"></i>',
    '<i class="fas fa-language fa-fw" aria-hidden="true"></i><span class="aksp-lang-name">{{ currentLangLabel() }}</span>'],
]);
// Arabic reads right to left: DSpace sets the page language but not its direction
{
  const f = 'src/app/core/locale/locale.service.ts';
  const a = 'this.document.documentElement.lang = lang;';
  const t = fs.readFileSync(f, 'utf8');
  if (t.split(a).length !== 3) throw new Error(`${f}: expected 2 of: ${a}`);
  fs.writeFileSync(f, t.split(a).join(`${a}\n      this.document.documentElement.dir = lang.startsWith('ar') ? 'rtl' : 'ltr';`));
}
// Record page: subjects show in the reader's language (the record stores the English name; see texts-subjects.js)
edit('src/app/item-page/field-components/metadata-values/metadata-values.component.html', [
  ['[queryParams]="getSearchQueryParams(value)">\n    {{ value }}', '[queryParams]="getSearchQueryParams(value)">\n    {{ (\'aksp.subject.\' + value) | translate: {default: value} }}'],
]);

// Texts: AKSP's own words in each language offered (see texts.js and config.yml)
const languages = require('./texts.js');
const dspaceGaps = require('./texts-dspace.js'); // DSpace's own texts it left in English
const pages = require('./texts-pages.js');    // About, Contributors and FAQ pages
const subjects = require('./texts-subjects.js'); // subject names in each language
const files = { en: 'en', fr: 'fr', pt: 'pt-PT', es: 'es', ar: 'ar' };
for (const [lang, ours] of Object.entries(languages)) {
  const texts = { ...(dspaceGaps[lang] || {}), ...ours, ...(pages[lang] || {}), ...(subjects[lang] || {}) };
  const f = `src/assets/i18n/${files[lang]}.json5`;
  let t = fs.readFileSync(f, 'utf8');
  for (const [k, v] of Object.entries(texts)) {
    const line = new RegExp(`^  "${k.replace(/\./g, '\.')}": .*$`, 'm');
    const now = `  ${JSON.stringify(k)}: ${JSON.stringify(v)},`;
    t = line.test(t) ? t.replace(line, now) : t.replace('{', `{\n${now}`);
  }
  // "DSpace" in the texts visitors and staff see
  t = t.replace(/^(  "(?:login|mydspace|nav|info\.feedback|register-page|error-page)[^"]*": )(".*")/gm,
    (m, k, v) => k + v.replace(/MyDSpace/g, 'My AKSP').replace(/DSpace/g, 'AKSP'));
  fs.writeFileSync(f, t);
}
// robots.txt: keep AI training crawlers out (K-Hub63 meeting, 3 July 2026: AI bots restricted even on public content).
// Search engines (Google, Bing) and OAI-PMH harvesting are not affected.
fs.appendFileSync('src/robots.txt.ejs', `
##########################
# AI training crawlers: not allowed
##########################
${['GPTBot', 'ChatGPT-User', 'OAI-SearchBot', 'ClaudeBot', 'anthropic-ai', 'CCBot', 'Google-Extended',
  'Applebot-Extended', 'Bytespider', 'PerplexityBot', 'Meta-ExternalAgent', 'Amazonbot', 'cohere-ai', 'Diffbot']
  .map((bot) => `User-agent: ${bot}\nDisallow: /\n`).join('\n')}`);
