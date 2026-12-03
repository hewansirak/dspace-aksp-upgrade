import { Injectable } from '@angular/core';
import {
  Observable,
  of,
} from 'rxjs';

import { MenuItemType } from '../shared/menu/menu-item-type.model';
import {
  AbstractMenuProvider,
  PartialMenuSection,
} from '../shared/menu/menu-provider.model';

const link = (text: string, url: string) => of([
  { visible: true, model: { type: MenuItemType.LINK, text, link: url } },
] as PartialMenuSection[]);

@Injectable()
export class HomeMenuProvider extends AbstractMenuProvider {
  public getSections(): Observable<PartialMenuSection[]> {
    return link('home.title', '/home');
  }
}

@Injectable()
export class AboutMenuProvider extends AbstractMenuProvider {
  public getSections(): Observable<PartialMenuSection[]> {
    return link('info.about.title', '/info/about');
  }
}
