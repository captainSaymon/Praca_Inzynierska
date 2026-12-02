import { inject, Injectable, PLATFORM_ID, signal } from '@angular/core';
import { isPlatformBrowser } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../env/env';
import { LoginRequest, LoginResponse, RegisterRequest, RegisterResponse } from '../../model/auth/auth.model';
import { response } from 'express';

const ACCESS_TOKEN = 'access_token';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly platformId = inject(PLATFORM_ID);
  private readonly isBrowser = isPlatformBrowser(this.platformId);
  private readonly authUrl = `${environment.url}/user`;

  readonly isAuthenticated = signal<boolean>(this.hasStoredToken());

  login(credentials: LoginRequest): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(`${this.authUrl}/login`, credentials).pipe(
      tap((response) => {
        if (response.access_token && this.isBrowser) {
            localStorage.setItem(ACCESS_TOKEN, response.access_token);
            this.isAuthenticated.set(true);
        }
      })
    );
  }

  register(paylaod: RegisterRequest): Observable<RegisterResponse> {
    return this.http.post<RegisterResponse>(`${this.authUrl}/register`, paylaod).pipe(
      tap((response) => {
        if (response.access_token && this.isBrowser) {
          localStorage.setItem(ACCESS_TOKEN, response.access_token);
          this.isAuthenticated.set(true);
        }
      })
    );
  }

  logOut(): void {
    if (this.isBrowser) {
      localStorage.removeItem(ACCESS_TOKEN);
    }
    this.isAuthenticated.set(false);
  }

  getToken(): string | null {
    if (!this.isBrowser) {
      return null;
    }
    return localStorage.getItem(ACCESS_TOKEN);
  }

  private hasStoredToken(): boolean {
    return Boolean(this.getToken());
  }
}