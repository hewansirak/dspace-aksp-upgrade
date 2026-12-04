import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

import { HomeNewsComponent as BaseComponent } from '../../../../../app/home-page/home-news/home-news.component';
import { ThemedSearchFormComponent } from '../../../../../app/shared/search-form/themed-search-form.component';

/**
 * Banner with the search box, and the four cards below it
 */
@Component({
  selector: 'ds-themed-home-news',
  styleUrls: ['./home-news.component.scss'],
  templateUrl: './home-news.component.html',
  imports: [
    RouterLink,
    ThemedSearchFormComponent,
    TranslateModule,
  ],
})
export class HomeNewsComponent extends BaseComponent {
  cards = [
    { key: 'recs', link: '/handle/aksp/36' },
    { key: 'partners', link: '/handle/aksp/43' },
    { key: 'au', link: '/handle/aksp/1' },
    { key: 'countries', link: '/browse/country' },
  ];
}
