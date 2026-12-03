import psycopg2
import os
from dotenv import load_dotenv
from modules.models import Movie

# Загружаем переменные из файла .env
load_dotenv()

class DatabaseManager:
    def __init__(self):
        """Инициализация подключения к базе данных"""
        try:
            self.conn = psycopg2.connect(
                dbname=os.getenv("DB_NAME"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT")
            )
            self.cursor = self.conn.cursor()
            print("Успешное подключение к базе данных!")
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            print("Проверьте настройки в файле .env и запущен ли PostgreSQL.")

    def add_movie(self, movie):
        """Добавление нового фильма в БД"""
        # Параметризованный запрос (защита от SQL-инъекций)
        query = """
            INSERT INTO movies (title, release_year, genre, director, status, rating, note) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        try:
            self.cursor.execute(query, (
                movie.title,
                movie.release_year,
                movie.genre,
                movie.director,
                movie.status,
                movie.rating,
                movie.note
            ))
            self.conn.commit()
            print(f"Фильм '{movie.title}' успешно добавлен!")
        except Exception as e:
            print(f"Ошибка при добавлении фильма: {e}")
            self.conn.rollback()

    def get_all_movies(self):
        """Получение всех фильмов из БД в виде списка объектов Movie"""
        try:
            self.cursor.execute("SELECT * FROM movies ORDER BY id")
            rows = self.cursor.fetchall()
            movies = []
            for row in rows:
                # Преобразуем строку из БД в объект класса Movie
                movie = Movie(
                    id=row[0], title=row[1], release_year=row[2],
                    genre=row[3], director=row[4], status=row[5],
                    rating=row[6], note=row[7]
                )
                movies.append(movie)
            return movies
        except Exception as e:
            print(f"Ошибка при получении фильмов: {e}")
            return []

    def update_movie(self, movie_id, status, rating, note):
        """Обновление статуса, оценки и заметки к фильму"""
        query = "UPDATE movies SET status = %s, rating = %s, note = %s WHERE id = %s"
        try:
            self.cursor.execute(query, (status, rating, note, movie_id))
            self.conn.commit()
            print("Данные о фильме успешно обновлены!")
        except Exception as e:
            print(f"Ошибка при обновлении: {e}")
            self.conn.rollback()

    def delete_movie(self, movie_id):
        """Удаление фильма по его ID"""
        try:
            self.cursor.execute("DELETE FROM movies WHERE id = %s", (movie_id,))
            self.conn.commit()
            print("Фильм успешно удален!")
        except Exception as e:
            print(f"Ошибка при удалении: {e}")
            self.conn.rollback()

    def search_movies(self, title="", genre="", year=None):
        """Поиск фильмов по названию, жанру или году"""
        query = "SELECT * FROM movies WHERE 1=1"
        params = []

        # Динамически добавляем условия поиска, если пользователь что-то ввел
        if title:
            query += " AND title ILIKE %s"  # ILIKE - регистронезависимый поиск
            params.append(f"%{title}%")
        if genre:
            query += " AND genre ILIKE %s"
            params.append(f"%{genre}%")
        if year:
            query += " AND release_year = %s"
            params.append(year)

        try:
            self.cursor.execute(query, tuple(params))
            rows = self.cursor.fetchall()
            return [Movie(id=r[0], title=r[1], release_year=r[2], genre=r[3], director=r[4], status=r[5], rating=r[6], note=r[7]) for r in rows]
        except Exception as e:
            print(f"Ошибка при поиске: {e}")
            return []

    def get_statistics(self):
        """Сбор статистики: общее количество, средняя оценка, количество по жанрам"""
        stats = {}
        try:
            # 1. Общее количество фильмов
            self.cursor.execute("SELECT COUNT(*) FROM movies")
            stats['total_movies'] = self.cursor.fetchone()[0]

            # 2. Средняя оценка (только для просмотренных фильмов, где есть оценка)
            self.cursor.execute("SELECT ROUND(AVG(rating), 2) FROM movies WHERE rating IS NOT NULL")
            avg_rating = self.cursor.fetchone()[0]
            stats['avg_rating'] = avg_rating if avg_rating else 0

            # 3. Распределение по жанрам
            self.cursor.execute("SELECT genre, COUNT(*) FROM movies GROUP BY genre ORDER BY COUNT(*) DESC")
            stats['by_genre'] = self.cursor.fetchall()

            return stats
        except Exception as e:
            print(f"Ошибка при сборе статистики: {e}")
            return None

    def close(self):
        """Закрытие соединения с БД перед выходом"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("Соединение с БД закрыто.")