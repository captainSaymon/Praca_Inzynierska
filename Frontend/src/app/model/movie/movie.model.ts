export interface MovieResponse {
  id: number;
  title: string;
  original_title: string;
  overview: string;
  release_date: string;
  runtime: number;
  status: string;
  vote_average: number;
  vote_count: number;
  moviecheck_sum: number;
  moviecheck_count: number;
  popularity: number;
  budget: number;
  revenue: number;
  adult: boolean;
  origin_country: string[];
}