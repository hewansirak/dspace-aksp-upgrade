import { Component } from '@angular/core';
import {
  RouterLink,
  RouterLinkActive,
} from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

/** Photo banner and the links between the About, Contributors and FAQ pages. */
@Component({
  selector: 'ds-aksp-info-head',
  template: `
    <img class="au-info-banner" src="assets/dspace/images/aksp-reader.jpg" [alt]="'aksp.banner.alt' | translate">
    <nav class="au-info-nav" [attr.aria-label]="'aksp.nav.about' | translate">
      <a routerLink="/info/about" routerLinkActive="active">{{ 'aksp.nav.about' | translate }}</a>
      <a routerLink="/info/contributors" routerLinkActive="active">{{ 'aksp.nav.contrib' | translate }}</a>
      <a routerLink="/info/faq" routerLinkActive="active">{{ 'aksp.nav.faq' | translate }}</a>
    </nav>
  `,
  styles: [`
    :host { display: block; margin-bottom: 1.75rem; }
    .au-info-banner { display: block; width: 100%; height: 190px; object-fit: cover; object-position: center 40%; border-radius: 6px; }
    .au-info-nav { display: flex; flex-wrap: wrap; gap: .25rem 1.75rem; border-bottom: 1px solid #e2ddd7; margin-top: 1rem; }
    .au-info-nav a { color: #222; text-decoration: none; padding: .5rem 0; border-bottom: 3px solid transparent; margin-bottom: -1px; font-weight: 600; }
    .au-info-nav a:hover { border-bottom-color: #e2ddd7; }
    .au-info-nav a.active { border-bottom-color: var(--au-gold); color: #000; }
  `],
  imports: [RouterLink, RouterLinkActive, TranslateModule],
})
export class InfoHeadComponent {}

const PAGE = `:host { display: block; } .container { max-width: 900px; padding-top: .5rem; padding-bottom: 2.5rem; }
  h1 { margin-bottom: 1rem; } h2 { font-size: 1.35rem; margin: 2rem 0 .75rem; } p, li { line-height: 1.65; } li { margin-bottom: .4rem; }`;

@Component({
  selector: 'ds-aksp-about',
  template: `
    <div class="container">
      <ds-aksp-info-head></ds-aksp-info-head>
      <h1>{{ 'aksp.about.title' | translate }}</h1>
      <p>{{ 'aksp.about.p1' | translate }}</p>
      <p>{{ 'aksp.about.p2' | translate }}</p>
      <h2>{{ 'aksp.about.aims' | translate }}</h2>
      <ul>
        @for (n of [1, 2, 3, 4]; track n) { <li>{{ 'aksp.about.aim' + n | translate }}</li> }
      </ul>
      <h2>{{ 'aksp.about.find' | translate }}</h2>
      <p>{{ 'aksp.about.find.text' | translate }} <a routerLink="/community-list">{{ 'aksp.about.find.collections' | translate }}</a>
        {{ 'aksp.about.find.or' | translate }} <a routerLink="/browse/country">{{ 'aksp.about.find.countries' | translate }}</a>.</p>
      <h2>{{ 'aksp.about.history' | translate }}</h2>
      <p>{{ 'aksp.about.history.text' | translate }}</p>
      <h2>{{ 'aksp.about.contact' | translate }}</h2>
      <p>{{ 'aksp.about.contact.text' | translate }}<br>
        <a href="mailto:km@africanunion.org">km&#64;africanunion.org</a></p>
    </div>
  `,
  styles: [PAGE],
  imports: [RouterLink, TranslateModule, InfoHeadComponent],
})
export class AboutComponent {}

/** Contributing institutions, grouped, each linked to its collection. */
const GROUPS: [string, [string, string][]][] = [
  ['aksp.contrib.g.au', [['AfCFTA Secretariat', '2596'], ['African Capacity Building Foundation (ACBF)', '33'], ['African Centre for the Study and Research on Terrorism (ACSRT)', '34'],
    ['African Peer Review Mechanism (APRM)', '30'], ['AUDA-NEPAD', '29'], ['AU Inter-African Bureau for Animal Resources (AU-IBAR)', '31']]],
  ['aksp.contrib.g.rec', [['Arab Maghreb Union (AMU)', '37'], ['COMESA', '38'], ['East African Community (EAC)', '39'], ['ECOWAS', '40'], ['IGAD', '41'], ['SADC', '42']]],
  ['aksp.contrib.g.research', [['African Economic Research Consortium (AERC)', '2599'], ['African Studies Centre Leiden', '52'], ['ACCORD', '50'], ['ADEA', '53'], ['ECDPM', '51'],
    ['Nordic Africa Institute (NAI)', '48'], ['South African Institute of International Affairs (SAIIA)', '49'], ['University of Cape Town', '2598'], ['University of South Africa (UNISA)', '54']]],
  ['aksp.contrib.g.fin', [['African Development Bank (AfDB)', '46'], ['World Bank', '45']]],
];

@Component({
  selector: 'ds-aksp-contributors',
  template: `
    <div class="container">
      <ds-aksp-info-head></ds-aksp-info-head>
      <h1>{{ 'contrib.title' | translate }}</h1>
      <p>{{ 'aksp.contrib.intro' | translate }}</p>
      @for (g of groups; track g[0]) {
        <h2>{{ g[0] | translate }}</h2>
        <ul class="au-contrib">
          @for (i of g[1]; track i[1]) { <li><a [routerLink]="'/handle/aksp/' + i[1]">{{ i[0] }}</a></li> }
        </ul>
      }
      <h2>{{ 'aksp.contrib.why' | translate }}</h2>
      <ul>
        @for (n of [1, 2, 3, 4]; track n) { <li>{{ 'aksp.contrib.why' + n | translate }}</li> }
      </ul>
      <h2>{{ 'aksp.contrib.join' | translate }}</h2>
      <p>{{ 'aksp.contrib.join.text' | translate }} <a href="mailto:km@africanunion.org">km&#64;africanunion.org</a></p>
    </div>
  `,
  styles: [PAGE + `
    .au-contrib { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: .6rem; }
    .au-contrib li { margin: 0; }
    .au-contrib a { display: block; height: 100%; padding: .7rem .9rem; border: 1px solid #e2ddd7; border-left: 4px solid var(--au-green); border-radius: 4px;
      color: #000; text-decoration: none; line-height: 1.35; }
    .au-contrib a:hover, .au-contrib a:focus { border-color: var(--au-gold); border-left-color: var(--au-green); background: var(--au-green-lt); }
    :host-context([dir='rtl']) .au-contrib a { border-left-width: 1px; border-right: 4px solid var(--au-green); }
  `],
  imports: [RouterLink, TranslateModule, InfoHeadComponent],
})
export class ContributorsComponent {
  groups = GROUPS;
}

@Component({
  selector: 'ds-aksp-faq',
  template: `
    <div class="container">
      <ds-aksp-info-head></ds-aksp-info-head>
      <h1>{{ 'faq.title' | translate }}</h1>
      @for (n of [1, 2, 3, 4, 5, 6]; track n) {
        <details class="au-faq" [open]="n === 1">
          <summary>{{ 'aksp.faq.q' + n | translate }}</summary>
          <p>{{ 'aksp.faq.a' + n | translate }}</p>
        </details>
      }
    </div>
  `,
  styles: [PAGE + `
    .au-faq { border-bottom: 1px solid #e2ddd7; }
    .au-faq summary { cursor: pointer; padding: 1rem 0; font-weight: 600; font-size: 1.05rem; list-style-position: outside; }
    .au-faq summary:hover { color: var(--au-green); }
    .au-faq p { margin: 0 0 1rem; color: #222; }
  `],
  imports: [TranslateModule, InfoHeadComponent],
})
export class FaqComponent {}
