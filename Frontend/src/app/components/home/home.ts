import { Component, inject } from '@angular/core';
import { NavbarComponent } from '../navbar/navbar';
import { MoviesComponents } from '../movies/movies';
import { SearchComponents } from '../search/search';
import { SearchService } from '../../services/search/search.service';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [NavbarComponent, MoviesComponents, SearchComponents],
  templateUrl: './home.html',
  styleUrl: './home.scss',
})
export class HomeComponent {
  readonly searchService = inject(SearchService);
}