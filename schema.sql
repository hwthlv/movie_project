-- База данных для проекта "Каталог фильмов и система личных оценок"
-- PostgreSQL 16

-- Удаляем старые таблицы, если они были
DROP TABLE IF EXISTS ratings, movies, directors, genres CASCADE;

-- Одна таблица со всеми данными о фильмах
CREATE TABLE movies (
    id           SERIAL PRIMARY KEY,
    title        VARCHAR(255) NOT NULL,
    release_year INT CHECK (release_year > 1888),
    genre        VARCHAR(100),
    director     VARCHAR(255),
    status       VARCHAR(50) NOT NULL DEFAULT 'planned'
                 CHECK (status IN ('watched', 'planned')),  -- просмотрен / запланирован
    rating       INT CHECK (rating >= 1 AND rating <= 10),  -- личная оценка 1-10
    note         TEXT                                       -- короткая заметка
);

-- Тестовые данные
INSERT INTO movies (title, release_year, genre, director, status, rating, note) VALUES
('Начало', 2010, 'Фантастика', 'Кристофер Нолан', 'watched', 10, 'Фильм, который взрывает мозг'),
('Матрица', 1999, 'Фантастика', 'Лана Вачовски', 'watched', 9, 'Классика киберпанка'),
('Интерстеллар', 2014, 'Фантастика', 'Кристофер Нолан', 'planned', NULL, 'Надо посмотреть на выходных'),
('Отель Гранд Будапешт', 2014, 'Комедия', 'Уэс Андерсон', 'watched', 8, 'Очень красивый визуал');

SELECT * FROM movies;
