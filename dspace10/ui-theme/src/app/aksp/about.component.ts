import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'ds-aksp-about',
  template: `
    <div class="container">
      <h1>About AKSP</h1>
      <p>The African Union Knowledge Sharing Platform (AKSP) brings together documents, reports and research about Africa from the African Union, the Regional Economic Communities and partner institutions. Everything on the platform is open to the public.</p>
      <h2>Finding documents</h2>
      <p>Search by words from the title or the text of a document, then narrow the results by country, region, subject, type, language and date. You can also <a routerLink="/community-list">look through the collections</a> or <a routerLink="/browse/country">browse by country</a>.</p>
      <h2>Contact</h2>
      <p>Knowledge Management Unit, African Union Commission, Addis Ababa, Ethiopia<br>
        <a href="mailto:km@africanunion.org">km&#64;africanunion.org</a></p>
    </div>
  `,
  imports: [RouterLink],
})
export class AboutComponent {}
