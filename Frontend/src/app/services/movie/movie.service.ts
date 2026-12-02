import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from '../../../env/env';
import { MovieResponse } from '../../model/movie/movie.model';


@Injectable({
    providedIn: 'root',
})
export class MovieServices {
    private readonly http = inject(HttpClient);
    private readonly baseUrl = environment.url;

    getMovies(): Observable<MovieResponse[]> {
        return this.http.get<MovieResponse[]>(`${this.baseUrl}/pages/movie`)
    }
}