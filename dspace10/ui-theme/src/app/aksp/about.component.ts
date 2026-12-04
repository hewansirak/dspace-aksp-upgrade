import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'ds-aksp-about',
  template: `
    <div class="container">
      <h1>About AKSP</h1>
      <p>The African Union Knowledge Sharing Platform (AKSP) is the AU's home for African knowledge from beyond the Commission: research, policy analysis and reports from the Regional Economic Communities, think tanks, universities and partner institutions.</p>
      <p>Items are chosen under a written collection policy and approved by AKSP reviewers, then tagged by AU subject, country, region and Agenda 2063 goal. Where a partner allows it, the file is kept here; otherwise AKSP links to the original. The AU's own records are kept by the AU Archives. Everything on the platform is open to the public.</p>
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
