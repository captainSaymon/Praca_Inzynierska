CREATE SCHEMA IF NOT EXISTS MovieCheckDataBase;



CREATE TABLE IF NOT EXISTS MovieCheckDataBase.arraymovie (
    id INT PRIMARY KEY,
    original_title VARCHAR(100) NOT NULL,
	popularity NUMERIC NOT NULL
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.arrayperson (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
	popularity NUMERIC NOT NULL
);


CREATE TABLE IF NOT EXISTS MovieCheckDataBase.movie (
	id INT PRIMARY KEY,
	adult BOOLEAN NOT NULL,
	budget BIGINT,
	origin_country TEXT[],
	original_title VARCHAR(255),
	overview TEXT,
	popularity FLOAT,
	poster_path TEXT,
	release_date DATE,
	revenue BIGINT,
	runtime INT,
	status VARCHAR(50),
	title VARCHAR(255) NOT NULL,
	vote_average REAL,
	vote_count INT,
	moviecheck_sum BIGINT NOT NULL DEFAULT 0,
	moviecheck_count INT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.person (
    id INT PRIMARY KEY,
    biography TEXT,
    birthday DATE,
    deathday DATE,
    gender INT NOT NULL,
    known_for_department TEXT,
    name VARCHAR(100) NOT NULL,
    place_of_birth TEXT,
	popularity FLOAT,
	profile_path TEXT
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.genre (
    id INT PRIMARY KEY,
	name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.production (
    id INT PRIMARY KEY,
	name VARCHAR(200) NOT NULL
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.cast (
	id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_person INT NOT NULL,
	id_movie INT NOT NULL,
	character VARCHAR(100),
	department TEXT,
	credit_order INT,

	CONSTRAINT foreign_key_id_person FOREIGN KEY (id_person) REFERENCES MovieCheckDataBase.person(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.moviegenres (
    id_genre INT NOT NULL,
	id_movie INT NOT NULL,

	PRIMARY KEY (id_genre, id_movie),

	CONSTRAINT foreign_key_id_genre FOREIGN KEY (id_genre) REFERENCES MovieCheckDataBase.genre(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.movieproduction (
    id_production INT NOT NULL,
	id_movie INT NOT NULL,

	PRIMARY KEY (id_production, id_movie),

	CONSTRAINT foreign_key_id_production FOREIGN KEY (id_production) REFERENCES MovieCheckDataBase.production(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.images (
    id INTEGER NOT NULL,
    type_data VARCHAR(16) NOT NULL CHECK (type_data IN ('movie', 'person', 'user')),
    image_data BYTEA,

    PRIMARY KEY (id, type_data)
);








CREATE TABLE IF NOT EXISTS MovieCheckDataBase.verifiedaccount (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    nickname TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    birthday DATE NOT NULL,
    code TEXT NOT NULL,
    code_expires TIMESTAMPTZ NOT NULL,
    created TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires TIMESTAMPTZ NOT NULL DEFAULT (NOW() + INTERVAL '30 minutes'),
    attempts INT NOT NULL DEFAULT 0,
    send_count INT NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.users (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	email TEXT UNIQUE NOT NULL,
	nickname TEXT UNIQUE NOT NULL,
	password TEXT NOT NULL,
	birthday DATE NOT NULL,
	gender INT,
	name TEXT,
	description VARCHAR(500) DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.rating (
	id_user INT NOT NULL,
	id_movie INT NOT NULL,
	rate INT NOT NULL CHECK (rate >= 1 AND rate <= 10),

	PRIMARY KEY (id_user, id_movie),

	CONSTRAINT foreign_key_id_user FOREIGN KEY (id_user) REFERENCES MovieCheckDataBase.users(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.favorite (
	id_user INT NOT NULL,
	id_movie INT NOT NULL,
	added_date DATE NOT NULL DEFAULT CURRENT_DATE,

	PRIMARY KEY (id_user, id_movie),

	CONSTRAINT foreign_key_id_user FOREIGN KEY (id_user) REFERENCES MovieCheckDataBase.users(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.watchlist (
	id_user INT NOT NULL,
	id_movie INT NOT NULL,
	added_date DATE NOT NULL DEFAULT CURRENT_DATE,

	PRIMARY KEY (id_user, id_movie),

	CONSTRAINT foreign_key_id_user FOREIGN KEY (id_user) REFERENCES MovieCheckDataBase.users(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCheckDataBase.review (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	id_user INT NOT NULL,
	id_movie INT NOT NULL,
	text_review TEXT NOT NULL,
	created_date DATE NOT NULL DEFAULT CURRENT_DATE,

	CONSTRAINT foreign_key_id_user FOREIGN KEY (id_user) REFERENCES MovieCheckDataBase.users(id) ON DELETE CASCADE,
	CONSTRAINT foreign_key_id_movie FOREIGN KEY (id_movie) REFERENCES MovieCheckDataBase.movie(id) ON DELETE CASCADE
);



CREATE INDEX idx_rating_movie ON MovieCheckDataBase.rating(id_movie);
CREATE INDEX idx_review_movie ON MovieCheckDataBase.review(id_movie);
CREATE INDEX idx_favorite_movie ON MovieCheckDataBase.favorite(id_movie);
CREATE INDEX idx_watchlist_movie ON MovieCheckDataBase.watchlist(id_movie);
CREATE INDEX idx_moviegenres_movie ON MovieCheckDataBase.moviegenres(id_movie);
CREATE INDEX idx_movieproduction_movie ON MovieCheckDataBase.movieproduction(id_movie);
CREATE INDEX idx_cast_movie ON MovieCheckDataBase.cast(id_movie);
CREATE INDEX idx_cast_person ON MovieCheckDataBase.cast(id_person);
CREATE INDEX idx_images ON MovieCheckDataBase.images(type_data);
CREATE INDEX idx_genre_name ON MovieCheckDataBase.genre (name);
CREATE INDEX idx_moviegenres_id_movie ON MovieCheckDataBase.moviegenres (id_movie);



/* Trigger do zapisywania danych ocen dal filmow */
CREATE OR REPLACE FUNCTION MovieCheckDataBase.fn_rating_after_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE MovieCheckDataBase.movie
    SET moviecheck_sum = moviecheck_sum + NEW.rate,
        moviecheck_count = moviecheck_count + 1
    WHERE id = NEW.id_movie;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_rating_after_insert
AFTER INSERT ON MovieCheckDataBase.rating
FOR EACH ROW
EXECUTE FUNCTION MovieCheckDataBase.fn_rating_after_insert();