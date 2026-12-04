import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

@Component({
  selector: 'ds-aksp-about',
  template: `
    <div class="container">
      <h1>{{ 'aksp.about.title' | translate }}</h1>
      <p>{{ 'aksp.about.p1' | translate }}</p>
      <p>{{ 'aksp.about.p2' | translate }}</p>
      <h2>{{ 'aksp.about.find' | translate }}</h2>
      <p>{{ 'aksp.about.find.text' | translate }} <a routerLink="/community-list">{{ 'aksp.about.find.collections' | translate }}</a>
        {{ 'aksp.about.find.or' | translate }} <a routerLink="/browse/country">{{ 'aksp.about.find.countries' | translate }}</a>.</p>
      <h2>{{ 'aksp.about.contact' | translate }}</h2>
      <p>{{ 'aksp.about.contact.text' | translate }}<br>
        <a href="mailto:km@africanunion.org">km&#64;africanunion.org</a></p>
    </div>
  `,
  imports: [RouterLink, TranslateModule],
})
export class AboutComponent {}
