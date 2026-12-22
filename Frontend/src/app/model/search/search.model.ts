export interface SearchMovieItem {
  id: number;
  title: string;
  release_date: string | null;
}

export interface SearchPersonItem {
  id: number;
  name: string;
}

export interface SearchUserItem {
  id: number;
  nickname: string;
}

export interface SearchResponse {
  movie: SearchMovieItem[];
  person: SearchPersonItem[];
  user: SearchUserItem[];
}