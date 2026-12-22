import { HttpClient, HttpErrorResponse, HttpParams } from '@angular/common/http';
import { computed, DestroyRef, inject, Injectable, signal } from '@angular/core';
import { catchError, debounceTime, distinctUntilChanged, filter, Observable, of, Subject, switchMap, tap } from 'rxjs';
import { environment } from '../../../env/env';
import { SearchMovieItem, SearchPersonItem, SearchResponse, SearchUserItem } from '../../model/search/search.model';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';


@Injectable({
    providedIn: 'root',
})
export class SearchService {
    private readonly http = inject(HttpClient);
    private readonly destroyRef = inject(DestroyRef);
    private readonly baseUrl = environment.url;
    private readonly rawQuery$ = new Subject<string>();
    readonly query = signal('');
    readonly movies = signal<SearchMovieItem[]>([]);
    readonly persons = signal<SearchPersonItem[]>([]);
    readonly user = signal<SearchUserItem[]>([]);
    readonly loading = signal(false);
    readonly errorMessage = signal<string | null>(null);
    readonly isSearching = computed(() => this.query().trim().length > 0);

    constructor() {
        this.rawQuery$.pipe(debounceTime(250), distinctUntilChanged(), tap((data) => {
            const trimmed = data.trim();
            this.query.set(data);
            this.errorMessage.set(null);

            if (!trimmed) {
                this.movies.set([]);
                this.persons.set([]);
                this.user.set([]);
                this.loading.set(false);
            }
        }),
        filter((data) => data.trim().length > 0),
        tap(() => this.loading.set(true)),
        switchMap((data) => {
            const params = new HttpParams().set('q', data.trim());
            return this.http.get<SearchResponse>(`${this.baseUrl}/search`, {params}).pipe(
            catchError((err: HttpErrorResponse) => {
                this.loading.set(false);
                this.errorMessage.set(err.error?.detail ?? `Błąd wyszukiwania (HTTP ${err.status})`);
                return of(null);
                })
            );
            }),
            takeUntilDestroyed(this.destroyRef)
        ).subscribe((res) => {
            if (!res) {
            return;
            }
            this.movies.set(res.movie ?? []);
            this.persons.set(res.person ?? []);
            this.user.set(res.user ?? []);
            this.loading.set(false);
        });
    }

    setQuery(value: string): void {
        this.query.set(value);
        this.rawQuery$.next(value);
    }

    clear(): void {
        this.setQuery('');
    }
}