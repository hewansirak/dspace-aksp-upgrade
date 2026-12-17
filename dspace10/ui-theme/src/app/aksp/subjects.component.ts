import { isPlatformBrowser } from '@angular/common';
import { ChangeDetectorRef, Component, Inject, OnInit, PLATFORM_ID } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

import { SUBJECT_GROUPS } from './subjects.data';

// One icon and colour per subject group (Font Awesome, already part of DSpace)
const LOOK: Record<string, [string, string]> = {
  g1: ['fa-earth-africa', '#7a5a1e'], g2: ['fa-dove', '#1d6fa5'], g3: ['fa-scale-balanced', '#55636f'], g4: ['fa-chart-line', '#a8741a'],
  g5: ['fa-seedling', '#2e7d32'], g6: ['fa-bolt', '#8a5300'], g7: ['fa-people-group', '#b5533c'], g8: ['fa-book-open', '#8e4a80'],
};

/**
 * Subject guide: the AKSP subject list in its eight themes, each theme a bar that opens to show its subjects
 * and how many records each has. A subject opens the search filtered on it. Replaces the flat "By Subject" list.
 */
@Component({
  selector: 'ds-aksp-subjects',
  template: `
    <div class="container">
      <h1>{{ 'aksp.subjects.title' | translate }}</h1>
      <p class="sg-intro">{{ 'aksp.subjects.intro' | translate }}</p>
      <label class="sg-find">
        <i class="fas fa-magnifying-glass" aria-hidden="true"></i>
        <input type="search" [placeholder]="'aksp.subjects.find' | translate" [attr.aria-label]="'aksp.subjects.find' | translate"
               (input)="q = $any($event.target).value.trim().toLowerCase()">
      </label>
      @for (g of groups; track g.id) {
        @if (shown(g).length) {
          <details class="sg" [open]="q.length > 0 || g.id === 'g1'">
            <summary>
              <span class="sg-icon" [style.background]="g.color" aria-hidden="true"><i class="fas" [class]="'fas ' + g.icon"></i></span>
              <span class="sg-name">{{ 'aksp.sg.' + g.id | translate }}</span>
              @if (counts) { <span class="sg-total">{{ total(g) }}</span> }
              <i class="fas fa-chevron-down sg-arrow" aria-hidden="true"></i>
            </summary>
            <ul class="sg-list">
              @for (s of shown(g); track s) {
                <li>
                  @if (!counts || counts[s]) {
                    <a routerLink="/search" [queryParams]="{ 'f.subject': s + ',equals' }">{{ ('aksp.subject.' + s) | translate: {default: s} }}</a>
                    @if (counts) { <span class="sg-count">{{ counts[s] }}</span> }
                  } @else {
                    <span class="sg-empty">{{ ('aksp.subject.' + s) | translate: {default: s} }}</span>
                  }
                </li>
              }
            </ul>
          </details>
        }
      }
    </div>
  `,
  styles: [`
    :host { display: block; }
    .container { max-width: 1000px; padding-top: .5rem; padding-bottom: 3rem; }
    h1 { margin-bottom: .4rem; }
    .sg-intro { color: #333; margin-bottom: 1.25rem; }
    .sg-find { display: flex; align-items: center; gap: .6rem; max-width: 460px; margin: 0 0 1.5rem; padding: .55rem .9rem;
      border: 1px solid #d9cfba; border-radius: 6px; background: #fff; }
    .sg-find i { color: var(--au-gold-dark); }
    .sg-find input { border: 0; outline: 0; flex: 1; font-size: 1rem; background: transparent; }
    .sg-find:focus-within { border-color: var(--au-gold-dark); box-shadow: 0 0 0 3px rgba(192, 162, 101, .35); }
    .sg { margin-bottom: .6rem; border-radius: 0 28px 28px 0; background: #f5f2ec; border-left: 5px solid var(--au-gold); }
    .sg[open] { background: #fff; box-shadow: 0 3px 14px rgba(0, 0, 0, .08); }
    summary { list-style: none; display: flex; align-items: center; gap: 1rem; padding: .85rem 1.4rem .85rem 1rem; cursor: pointer; }
    summary::-webkit-details-marker { display: none; }
    summary:focus-visible { outline: 3px solid var(--au-gold-dark); outline-offset: 2px; }
    .sg-icon { flex: 0 0 42px; height: 42px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 1.2rem; border-radius: 4px; }
    .sg-name { flex: 1; font-family: Georgia, 'Times New Roman', serif; font-weight: 700; font-size: 1.02rem; text-transform: uppercase;
      letter-spacing: .03em; color: var(--au-gold-deep); }
    .sg-total { font-size: .85rem; color: #444; background: #fff; border: 1px solid #d9cfba; border-radius: 999px; padding: .1rem .65rem; }
    .sg[open] .sg-total { background: var(--au-cream); }
    .sg-arrow { color: var(--au-gold-dark); transition: transform .15s ease-in-out; }
    .sg[open] .sg-arrow { transform: rotate(180deg); }
    .sg-list { list-style: none; margin: 0; padding: .25rem 1.4rem 1.25rem 4.3rem;
      display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: .15rem 1.75rem; }
    .sg-list li { display: flex; justify-content: space-between; align-items: baseline; gap: .5rem; padding: .4rem 0; border-bottom: 1px solid #efeae1; }
    .sg-list a { color: #000; text-decoration: none; }
    .sg-list a:hover, .sg-list a:focus { color: var(--au-gold-dark); text-decoration: underline; }
    .sg-count { font-size: .8rem; color: #444; }
    .sg-empty { color: #767676; }
    :host-context([dir='rtl']) .sg { border-left: 0; border-right: 5px solid var(--au-gold); border-radius: 28px 0 0 28px; }
    :host-context([dir='rtl']) .sg-list { padding: .25rem 4.3rem 1.25rem 1.4rem; }
    @media (max-width: 575px) { .sg-list { padding-left: 1.25rem; } .sg-name { font-size: .92rem; } }
    @media (prefers-reduced-motion: reduce) { .sg-arrow { transition: none; } }
  `],
  imports: [RouterLink, TranslateModule],
})
export class SubjectsComponent implements OnInit {
  groups = SUBJECT_GROUPS.map((g) => ({ ...g, icon: (LOOK[g.id] || ['fa-tag'])[0], color: (LOOK[g.id] || ['', '#55636f'])[1] }));
  counts: Record<string, number> | null = null;
  q = '';

  constructor(@Inject(PLATFORM_ID) private platform: object, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    if (!isPlatformBrowser(this.platform)) return;          // counts load in the browser; the page itself works without them
    fetch('server/api/discover/facets/subject?size=500')
      .then((r) => r.json())
      .then((d) => {
        const c: Record<string, number> = {};
        for (const v of d?._embedded?.values || []) c[v.label] = v.count;
        this.counts = c;
        this.cdr.markForCheck();                            // the counts arrive after the page is drawn
      })
      .catch(() => { this.counts = null; });
  }

  shown(g: { subjects: string[] }): string[] {
    return this.q ? g.subjects.filter((s) => s.toLowerCase().includes(this.q)) : g.subjects;
  }

  total(g: { subjects: string[] }): number {
    return g.subjects.reduce((n, s) => n + (this.counts?.[s] || 0), 0);
  }
}
