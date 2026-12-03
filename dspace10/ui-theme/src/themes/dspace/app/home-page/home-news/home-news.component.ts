import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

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
  ],
})
export class HomeNewsComponent extends BaseComponent {
  cards = [
    { title: 'AU Documents', text: 'Decisions, reports and publications', link: '/handle/aksp/1' },
    { title: 'Regional Communities', text: 'Knowledge from the RECs', link: '/handle/aksp/36' },
    { title: 'Partner Knowledge', text: 'Research from partner institutions', link: '/handle/aksp/43' },
    { title: 'Countries', text: 'Browse by country', link: '/browse/country' },
  ];
}
