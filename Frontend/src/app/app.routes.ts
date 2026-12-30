import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () => import('./components/login/login').then((m) => m.LoginComponent),
  },

  {
    path: 'register',
    loadComponent: () => import('./components/register/register').then((m) => m.RegisterComponent),
  },

  {
    path: 'verifiaction',
    loadComponent: () => import('./components/verification/verification').then((m) => m.VerificationComponent),
  },

  {
    path: 'movies',
    loadComponent: () => import('./components/movies/movies').then((m) => m.MoviesComponents),
  },
  
  {
    path: '',
    redirectTo: 'movies',
    pathMatch: 'full',
  },
];