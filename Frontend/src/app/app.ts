import { Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { NavbarComponent } from './components/navbar/navbar';
import { SearchComponents } from './components/search/search';
import { SearchService } from './services/search/search.service';

@Component({
  imports: [RouterOutlet, NavbarComponent, SearchComponents],
  selector: 'app-root',
  styleUrl: './app.scss',
  templateUrl: './app.html',
})
export class App {
  readonly searchService = inject(SearchService);
}
