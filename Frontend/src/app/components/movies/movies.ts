import { Component, inject, OnInit, signal } from '@angular/core';
import { DatePipe, DecimalPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { MovieServices } from '../../services/movie/movie.service';
import { MovieResponse } from '../../model/movie/movie.model';

@Component({
  selector: 'app-movies',
  standalone: true,
  imports: [DatePipe, DecimalPipe],
  styleUrl: './movies.scss',
  templateUrl: './movies.html',
})
export class MoviesComponents implements OnInit{
  private readonly movieService = inject(MovieServices);
  readonly movies = signal<MovieResponse[]>([]);
  readonly loading = signal(true);
  readonly errorMessage = signal<string | null>(null);

  ngOnInit(): void {
    this.movieService.getMovies().subscribe({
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
}
