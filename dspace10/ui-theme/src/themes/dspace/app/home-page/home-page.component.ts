import { Component } from '@angular/core';

import { ThemedHomeNewsComponent } from '../../../../app/home-page/home-news/themed-home-news.component';
import { HomePageComponent as BaseComponent } from '../../../../app/home-page/home-page.component';
import { SuggestionsPopupComponent } from '../../../../app/notifications/suggestions/popup/suggestions-popup.component';
import { PartnersComponent } from './partners/partners.component';
import { StatsComponent } from './stats/stats.component';
import { ThemesComponent } from './themes/themes.component';

@Component({
  selector: 'ds-themed-home-page',
  template: `
    <ds-home-news></ds-home-news>
    <ds-aksp-themes></ds-aksp-themes>
    <ds-aksp-stats></ds-aksp-stats>
    <ds-aksp-partners></ds-aksp-partners>
    <ds-suggestions-popup></ds-suggestions-popup>
  `,
  imports: [
    PartnersComponent,
    StatsComponent,
    SuggestionsPopupComponent,
    ThemedHomeNewsComponent,
    ThemesComponent,
  ],
})
export class HomePageComponent extends BaseComponent {}
