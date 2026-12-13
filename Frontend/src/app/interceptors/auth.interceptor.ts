import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { AuthService } from '../services/auth/auth.service';
import { environment } from '../../env/env';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
    const router = inject(Router);
    const authService = inject(AuthService);
    const token = authService.getToken();
    const isApiRequest = req.url.startsWith(environment.url);
    const authReq = isApiRequest && token ? req.clone({setHeaders: {Authorization: `Bearer ${token}`}}) : req;

    return next(authReq).pipe(catchError((error: HttpErrorResponse) => {
        if (error.status === 401) {
            authService.logOut();
            router.navigate(['/login']);
        }
        return throwError(() => error);
    }));
};