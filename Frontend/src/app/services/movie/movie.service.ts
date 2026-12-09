import { HttpClient, HttpParams } from '@angular/common/http';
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

    getMovies(page: number, numberPerPage: number = 10): Observable<MovieResponse[]> {
        const params = new HttpParams().set('page', page).set('number_per_page', numberPerPage);
        return this.http.get<MovieResponse[]>(`${this.baseUrl}/pages/movie`, {params})
    }
}