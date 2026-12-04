import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

/**
 * The seven Agenda 2063 aspirations as tiles. Each tile searches the AKSP subjects that belong to it.
 * Prototype: once records carry their own Agenda 2063 field, the tiles should filter on that field instead.
 */
const ASPIRATIONS: string[][] = [
  ['Economic development', 'Trade', 'African Continental Free Trade Area (AfCFTA)', 'Industrialization',
    'Private sector and entrepreneurship', 'Investment', 'Employment and labour', 'Agriculture and food security',
    'Climate change', 'Environment', 'Water', 'Energy', 'Health', 'Education', 'Poverty and inequality',
    'Science, technology and innovation'],
  ['Regional integration', 'Regional economic communities', 'Pan-Africanism', 'African Union', 'Agenda 2063',
    'African Continental Free Trade Area (AfCFTA)', 'Transport', 'Migration and refugees'],
  ['Governance', 'Democracy', 'Elections', 'Constitutional law', 'Public administration', 'Corruption',
    'Human rights', 'International law', 'Courts and judiciary', 'Civil society'],
  ['Peace and security', 'Peacekeeping', 'Conflict prevention', 'Conflict resolution and mediation',
    'Post-conflict reconstruction', 'Terrorism and violent extremism', 'Organized crime', 'Maritime security',
    'Security sector reform', 'Border issues'],
  ['Culture and arts', 'Cultural heritage', 'History', 'Colonialism and liberation movements',
    'Slavery and slave trade', 'Languages', 'Literature', 'Religion'],
  ['Gender', 'Women', 'Violence against women', 'Youth', 'Children', 'Persons with disabilities',
    'Skills and vocational training', 'Social protection'],
  ['Foreign policy and international relations', 'United Nations', 'International cooperation and partnerships',
    'Development aid', 'Debt', 'African diaspora', 'Space and earth observation'],
];

@Component({
  selector: 'ds-aksp-themes',
  template: `
    <section class="au-themes" aria-labelledby="au-themes-head">
      <div class="au-section-head">
        <h2 id="au-themes-head">{{ 'aksp.themes.head' | translate }}</h2>
        <p>{{ 'aksp.themes.intro' | translate }}</p>
      </div>
      <div class="au-themes__grid">
        @for (tile of tiles; track tile.n) {
          <a class="au-theme" routerLink="/search" [queryParams]="{ query: tile.query }">
            <span class="au-theme__n" aria-hidden="true">{{ tile.n }}</span>
            <strong>{{ 'aksp.asp.' + tile.n | translate }}</strong>
            <span>{{ 'aksp.asp.' + tile.n + '.text' | translate }}</span>
          </a>
        }
      </div>
    </section>
  `,
  styles: [`
    :host { display: block; }
    .au-themes { max-width: var(--au-width); margin: 0 auto 3rem; padding: 0 1.5rem; }
    .au-section-head { border-bottom: 2px solid var(--au-gold); margin-bottom: 1.5rem; padding-bottom: .5rem; }
    .au-section-head h2 { color: #000; font-size: 1.5rem; margin: 0 0 .25rem; }
    .au-section-head p { color: #333; margin: 0; }
    .au-themes__grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 1rem; }
    .au-theme {
      display: flex; flex-direction: column; gap: .3rem;
      background: #fff; border: 1px solid #e2ddd7; border-left: 4px solid var(--au-green);
      border-radius: 6px; padding: 1rem 1.1rem; color: #000; text-decoration: none;
      transition: box-shadow .15s ease-in-out, transform .15s ease-in-out;
    }
    .au-theme:hover, .au-theme:focus { box-shadow: 0 6px 18px rgba(0, 0, 0, .1); transform: translateY(-2px); text-decoration: none; color: #000; }
    .au-theme__n {
      display: inline-flex; align-items: center; justify-content: center;
      width: 2rem; height: 2rem; border-radius: 50%;
      background: var(--au-green-lt); color: var(--au-green); font-weight: 700;
    }
    .au-theme strong { font-size: 1.05rem; }
    .au-theme span:last-child { color: #333; font-size: .9rem; }
    @media (prefers-reduced-motion: reduce) { .au-theme { transition: none; } }
  `],
  imports: [RouterLink, TranslateModule],
})
export class ThemesComponent {
  tiles = ASPIRATIONS.map((subjects, i) => ({
    n: i + 1,
    query: 'dc.subject:(' + subjects.map((s) => `"${s}"`).join(' OR ') + ')',
  }));
}
