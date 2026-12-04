import { AsyncPipe } from '@angular/common';
import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';

import { RecentItemListComponent } from '../../../../../app/home-page/recent-item-list/recent-item-list.component';
import { ThemedThumbnailComponent } from '../../../../../app/thumbnail/themed-thumbnail.component';

/**
 * The newest publications as rows of covers
 */
@Component({
  selector: 'ds-aksp-covers',
  styleUrls: ['./covers.component.scss'],
  templateUrl: './covers.component.html',
  imports: [
    AsyncPipe,
    RouterLink,
    ThemedThumbnailComponent,
    TranslateModule,
  ],
})
export class CoversComponent extends RecentItemListComponent {}
