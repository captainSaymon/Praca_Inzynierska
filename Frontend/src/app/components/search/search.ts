import { Component, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { SearchService } from '../../services/search/search.service';

@Component({
  selector: 'app-search',
  standalone: true,
  imports: [DatePipe],
  styleUrl: './search.scss',
  templateUrl: './search.html',
})
export class SearchComponents {
  readonly searchService = inject(SearchService);
}
