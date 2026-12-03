import { Component } from '@angular/core';

import { ThemedHomeNewsComponent } from '../../../../app/home-page/home-news/themed-home-news.component';
import { HomePageComponent as BaseComponent } from '../../../../app/home-page/home-page.component';
import { SuggestionsPopupComponent } from '../../../../app/notifications/suggestions/popup/suggestions-popup.component';
import { CoversComponent } from './covers/covers.component';

@Component({
  selector: 'ds-themed-home-page',
  template: `
    <ds-home-news></ds-home-news>
    <ds-aksp-covers></ds-aksp-covers>
    <ds-suggestions-popup></ds-suggestions-popup>
  `,
  imports: [
    CoversComponent,
    SuggestionsPopupComponent,
    ThemedHomeNewsComponent,
  ],
})
export class HomePageComponent extends BaseComponent {}
