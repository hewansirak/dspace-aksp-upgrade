import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

/**
 * Partner strip: each name opens that partner's records in AKSP (its collection). Names stand in for logos.
 * To use a logo, put the file in assets/dspace/images/partners/ and set "logo" below.
 */
@Component({
  selector: 'ds-aksp-partners',
  template: `
    <section class="au-partners" aria-labelledby="au-partners-head">
      <div class="au-section-head">
        <h2 id="au-partners-head">{{ 'aksp.partners.head' | translate }}</h2>
        <p>{{ 'aksp.partners.intro' | translate }}</p>
      </div>
      <ul class="au-partners__row">
        @for (p of partners; track p.short) {
          <li>
            <a class="au-partner" [routerLink]="p.link" [queryParams]="p.query" [title]="p.name">
              @if (p.logo) {
                <img [src]="p.logo" [alt]="p.name">
              } @else {
                <strong>{{ p.short }}</strong>
                <span>{{ p.name }}</span>
              }
            </a>
          </li>
        }
      </ul>
    </section>
  `,
  styles: [`
    :host { display: block; background: #fff; border-top: 1px solid #e2ddd7; }
    .au-partners { max-width: var(--au-width); margin: 0 auto; padding: 2.5rem 1.5rem 3rem; }
    .au-section-head { border-bottom: 2px solid var(--au-gold); margin-bottom: 1.5rem; padding-bottom: .5rem; }
    .au-section-head h2 { color: #000; font-size: 1.5rem; margin: 0 0 .25rem; }
    .au-section-head p { color: #333; margin: 0; }
    .au-partners__row {
      list-style: none; margin: 0; padding: 0;
      display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 1rem;
    }
    .au-partner {
      display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center;
      height: 96px; padding: .75rem; border: 1px solid #e2ddd7; border-radius: 6px;
      color: #000; text-decoration: none; filter: grayscale(1); opacity: .85;
      transition: filter .15s ease-in-out, opacity .15s ease-in-out;
    }
    .au-partner:hover, .au-partner:focus { filter: none; opacity: 1; border-color: var(--au-gold); text-decoration: none; color: #000; }
    .au-partner strong { font-size: 1.15rem; letter-spacing: .02em; }
    .au-partner span { font-size: .75rem; color: #444; line-height: 1.2; margin-top: .2rem; }
    .au-partner img { max-width: 100%; max-height: 60px; object-fit: contain; }
  `],
  imports: [RouterLink, TranslateModule],
})
export class PartnersComponent {
  partners = [
    { short: 'ISS', name: 'Institute for Security Studies', link: '/handle/aksp/2762', query: null, logo: '' },
    { short: 'World Bank', name: 'The World Bank Group', link: '/handle/aksp/45', query: null, logo: '' },
    { short: 'NAI', name: 'Nordic Africa Institute', link: '/handle/aksp/48', query: null, logo: '' },
    { short: 'UNISA', name: 'University of South Africa', link: '/handle/aksp/54', query: null, logo: '' },
    { short: 'ECOWAS', name: 'Economic Community of West African States', link: '/handle/aksp/40', query: null, logo: '' },
    { short: 'IGAD', name: 'Intergovernmental Authority on Development', link: '/handle/aksp/41', query: null, logo: '' },
    { short: 'UNESCO', name: 'UN Educational, Scientific and Cultural Organization', link: '/handle/aksp/2761', query: null, logo: '' },
    { short: 'FAO', name: 'Food and Agriculture Organization of the UN', link: '/handle/aksp/2760', query: null, logo: '' },
    { short: 'AfCFTA', name: 'African Continental Free Trade Area Secretariat', link: '/handle/aksp/2596', query: null, logo: '' },
    { short: 'AfDB', name: 'African Development Bank Group', link: '/handle/aksp/46', query: null, logo: '' },
    { short: 'PAP', name: 'Pan-African Parliament', link: '/handle/aksp/2734', query: null, logo: '' },
    { short: 'SAIIA', name: 'South African Institute of International Affairs', link: '/handle/aksp/49', query: null, logo: '' },
    { short: 'APRM', name: 'African Peer Review Mechanism', link: '/handle/aksp/30', query: null, logo: '' },
  ];
}
