import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

/**
 * Partner strip: each tile opens that partner's records in AKSP (its collection), with the partner's logo and name.
 * Logos are in assets/dspace/images/partners/ (from Wikimedia Commons / Wikipedia, NAI and SAIIA from their own sites).
 * A partner with no logo file (APRM) shows its short name instead.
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
                <img [src]="p.logo" alt="" loading="lazy">
                <span>{{ p.name }}</span>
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
      height: 128px; padding: .75rem; border: 1px solid #e2ddd7; border-radius: 6px;
      color: #000; text-decoration: none;
      transition: border-color .15s ease-in-out, box-shadow .15s ease-in-out;
    }
    .au-partner:hover, .au-partner:focus { box-shadow: 0 2px 8px rgba(0,0,0,.08); border-color: var(--au-gold); text-decoration: none; color: #000; }
    .au-partner strong { font-size: 1.15rem; letter-spacing: .02em; }
    .au-partner span { font-size: .75rem; color: #444; line-height: 1.2; margin-top: .2rem; }
    .au-partner img { max-width: 100%; height: 56px; object-fit: contain; margin-bottom: .45rem; }
  `],
  imports: [RouterLink, TranslateModule],
})
export class PartnersComponent {
  // In alphabetical order of the name shown (a leading "The" is ignored)
  partners = [
    { short: 'AfCFTA', name: 'African Continental Free Trade Area Secretariat', link: '/handle/aksp/2596', query: null, logo: 'assets/dspace/images/partners/afcfta.svg' },
    { short: 'AfDB', name: 'African Development Bank Group', link: '/handle/aksp/46', query: null, logo: 'assets/dspace/images/partners/afdb.svg' },
    { short: 'APRM', name: 'African Peer Review Mechanism', link: '/handle/aksp/30', query: null, logo: '' },
    { short: 'ECOWAS', name: 'Economic Community of West African States', link: '/handle/aksp/40', query: null, logo: 'assets/dspace/images/partners/ecowas.svg' },
    { short: 'FAO', name: 'Food and Agriculture Organization of the UN', link: '/handle/aksp/2760', query: null, logo: 'assets/dspace/images/partners/fao.svg' },
    { short: 'ISS', name: 'Institute for Security Studies', link: '/handle/aksp/2762', query: null, logo: 'assets/dspace/images/partners/iss.svg' },
    { short: 'IGAD', name: 'Intergovernmental Authority on Development', link: '/handle/aksp/41', query: null, logo: 'assets/dspace/images/partners/igad.svg' },
    { short: 'NAI', name: 'Nordic Africa Institute', link: '/handle/aksp/48', query: null, logo: 'assets/dspace/images/partners/nai.svg' },
    { short: 'PAP', name: 'Pan-African Parliament', link: '/handle/aksp/2734', query: null, logo: 'assets/dspace/images/partners/pap.svg' },
    { short: 'SAIIA', name: 'South African Institute of International Affairs', link: '/handle/aksp/49', query: null, logo: 'assets/dspace/images/partners/saiia.png' },
    { short: 'UNESCO', name: 'UN Educational, Scientific and Cultural Organization', link: '/handle/aksp/2761', query: null, logo: 'assets/dspace/images/partners/unesco.svg' },
    { short: 'UNISA', name: 'University of South Africa', link: '/handle/aksp/54', query: null, logo: 'assets/dspace/images/partners/unisa.jpg' },
    { short: 'World Bank', name: 'The World Bank Group', link: '/handle/aksp/45', query: null, logo: 'assets/dspace/images/partners/worldbank.svg' },
  ];
}
