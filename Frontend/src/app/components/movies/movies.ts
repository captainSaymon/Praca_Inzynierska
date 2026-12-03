import { Component, inject, OnInit, signal, PLATFORM_ID } from '@angular/core';
import { DatePipe, DecimalPipe, isPlatformBrowser } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { MovieServices } from '../../services/movie/movie.service';
import { MovieResponse } from '../../model/movie/movie.model';
import { SearchService } from '../../services/search/search.service';



const STORAGE_PAGE_KEY = 'movies_page';
const STORAGE_PER_PAGE_KEY = 'movies_per_page';
const DEFAULT_PAGE = 0;
const DEFAULT_PER_PAGE = 10;

@Component({
  selector: 'app-movies',
  standalone: true,
  imports: [DatePipe, DecimalPipe],
  styleUrl: './movies.scss',
  templateUrl: './movies.html',
})
export class MoviesComponents implements OnInit{
  private readonly movieService = inject(MovieServices);
  private readonly searchService = inject(SearchService);
  private readonly platformId = inject(PLATFORM_ID);
  private readonly isBrowser = isPlatformBrowser(this.platformId);
  readonly movies = signal<MovieResponse[]>([]);
  readonly loading = signal(false);
  readonly errorMessage = signal<string | null>(null);
  readonly page = signal<number>(this.getPageNumebr());
  readonly numberPerPage = signal<number>(this.getPerPageNumber());

  ngOnInit(): void {
    this.loadPage();
  }

  private getPageNumebr() {
    if (!this.isBrowser) {
      return DEFAULT_PAGE;
    }
    const data = localStorage.getItem(STORAGE_PAGE_KEY);
    const parsed = data !== null ? Number.parseInt(data, 10) : Number.NaN;

    return Number.isInteger(parsed) && parsed >= 0? parsed : DEFAULT_PAGE;
  }

  private getPerPageNumber() {
    if (!this.isBrowser) {
      return DEFAULT_PER_PAGE;
    }
    const data = localStorage.getItem(STORAGE_PER_PAGE_KEY);
    const parsed = data !== null ? Number.parseInt(data, 10) : Number.NaN;

    return Number.isInteger(parsed) && parsed >= 0? parsed : DEFAULT_PER_PAGE;
  }

  private savePaginationData(page: number, numberPerPage: number) {
    if (!this.isBrowser) {
      return;
    }
    localStorage.setItem(STORAGE_PAGE_KEY, String(page));
    localStorage.setItem(STORAGE_PER_PAGE_KEY, String(numberPerPage));
  }

  loadPage() {
    this.loading.set(true);
    this.errorMessage.set(null);

    const currentPage = this.page();
    const currentPerPage = this.numberPerPage();
    this.savePaginationData(currentPage, currentPerPage);

    this.movieService.getMovies(currentPage, currentPerPage).subscribe({
      next: (data) => {
        this.movies.set(data);
        this.loading.set(false);
      },
      error: (err: HttpErrorResponse) => {
        this.loading.set(false);
        this.errorMessage.set(err.error?.detail ?? `Nie udało się pobrać filmów (HTTP ${err.status})`);
      },
    });
  }

  nextPage() {
    if (this.movies().length < this.numberPerPage()) {
      return;
    }
    this.page.update((current) => current+1);
    this.loadPage();
  }

  previousPage() {
    if (this.page() === 0) {
      return;
    }
    this.page.update((current) => current-1);
    this.loadPage();
  }

  changePageSize(size: number) {
    if (!Number.isInteger(size) || size <= 0) {
      return;
    }
    this.numberPerPage.set(size);
    this.page.set(0);
    this.loadPage();
  }
}
