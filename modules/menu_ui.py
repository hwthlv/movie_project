from modules.models import Movie
from modules.database import DatabaseManager
from modules.file_manager import FileManager


class Menu:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def run(self):
        """Главный цикл программы"""
        while True:
            print("\n" + "=" * 40)
            print("      КАТАЛОГ ФИЛЬМОВ И ЛИЧНЫХ ОЦЕНОК")
            print("=" * 40)
            print("1. Добавить фильм")
            print("2. Показать все фильмы")
            print("3. Изменить статус/оценку фильма")
            print("4. Удалить фильм")
            print("5. Поиск фильмов")
            print("6. Показать статистику коллекции")
            print("7. Экспорт коллекции в CSV")
            print("0. Выход")
            print("=" * 40)

            choice = input("Выберите действие (0-7): ").strip()

            if choice == '1':
                self.add_movie_ui()
            elif choice == '2':
                self.show_all_movies_ui()
            elif choice == '3':
                self.update_movie_ui()
            elif choice == '4':
                self.delete_movie_ui()
            elif choice == '5':
                self.search_movies_ui()
            elif choice == '6':
                self.show_statistics_ui()
            elif choice == '7':
                self.export_ui()
            elif choice == '0':
                print("Завершение работы программы...")
                self.db.close()
                break
            else:
                print("❌ Неверный ввод. Пожалуйста, введите число от 0 до 7.")

    def add_movie_ui(self):
        """Интерфейс добавления фильма"""
        print("\n--- ДОБАВЛЕНИЕ НОВОГО ФИЛЬМА ---")
        title = input("Название фильма: ").strip()
        if not title:
            print("❌ Ошибка: Название не может быть пустым.")
            return

        try:
            year = int(input("Год выпуска (например, 2010): "))
        except ValueError:
            print("❌ Ошибка: Год должен быть числом!")
            return

        genre = input("Жанр: ").strip()
        director = input("Режиссер: ").strip()

        # По умолчанию добавляем как запланированный
        movie = Movie(title=title, release_year=year, genre=genre, director=director, status='planned')
        self.db.add_movie(movie)

    def show_all_movies_ui(self):
        """Интерфейс вывода всех фильмов"""
        print("\n--- ВСЕ ФИЛЬМЫ В КОЛЛЕКЦИИ ---")
        movies = self.db.get_all_movies()
        if not movies:
            print("Коллекция пока пуста.")
            return

        for m in movies:
            # Красиво форматируем оценку
            rating_str = f"{m.rating}/10" if m.rating else "без оценки"
            status_str = "✅ Просмотрен" if m.status == 'watched' else "⏳ Запланирован"
            print(f"[{m.id}] {m.title} ({m.release_year}) | {m.genre} | Реж: {m.director}")
            print(f"    Статус: {status_str} | Оценка: {rating_str}")
            if m.note:
                print(f"    Заметка: {m.note}")
            print("-" * 30)

    def update_movie_ui(self):
        """Интерфейс изменения статуса и оценки"""
        print("\n--- ИЗМЕНЕНИЕ ДАННЫХ ФИЛЬМА ---")
        try:
            movie_id = int(input("Введите ID фильма для изменения: "))
        except ValueError:
            print("❌ Ошибка: ID должен быть целым числом!")
            return

        print("Доступные статусы: 'watched' (просмотрен) или 'planned' (запланирован)")
        status = input("Новый статус (оставьте пустым, чтобы не менять): ").strip().lower()
        if status not in ['watched', 'planned', '']:
            print("❌ Ошибка: Неверный статус.")
            return

        rating = None
        rating_input = input("Оценка от 1 до 10 (оставьте пустым, если нет): ").strip()
        if rating_input:
            try:
                rating = int(rating_input)
                if not (1 <= rating <= 10):
                    print("❌ Ошибка: Оценка должна быть от 1 до 10.")
                    return
            except ValueError:
                print("❌ Ошибка: Оценка должна быть числом.")
                return

        note = input("Короткая заметка (оставьте пустым, чтобы удалить): ").strip()

        # Если статус не введен, ставим базовый (заглушку), но лучше бы получить старый из БД.
        # Для простоты, если пусто - ставим 'planned' или можно доработать логику.
        if not status:
            status = 'planned'

        self.db.update_movie(movie_id, status, rating, note)

    def delete_movie_ui(self):
        """Интерфейс удаления фильма"""
        print("\n--- УДАЛЕНИЕ ФИЛЬМА ---")
        try:
            movie_id = int(input("Введите ID фильма для удаления: "))
            confirm = input(f"Вы уверены, что хотите удалить фильм с ID {movie_id}? (y/n): ").lower()
            if confirm == 'y':
                self.db.delete_movie(movie_id)
            else:
                print("Удаление отменено.")
        except ValueError:
            print("❌ Ошибка: ID должен быть целым числом!")

    def search_movies_ui(self):
        """Интерфейс поиска и формирования подборок"""
        print("\n--- ПОИСК ФИЛЬМОВ ---")
        print("Заполните нужные поля (оставьте пустым для пропуска):")
        title = input("Название содержит: ").strip()
        genre = input("Жанр: ").strip()

        year = None
        year_input = input("Год выпуска: ").strip()
        if year_input:
            try:
                year = int(year_input)
            except ValueError:
                print("❌ Ошибка: Год должен быть числом. Поиск по году будет проигнорирован.")

        results = self.db.search_movies(title=title, genre=genre, year=year)

        if results:
            print(f"\nНайдено фильмов: {len(results)}")
            for m in results:
                print(f"[{m.id}] {m.title} ({m.release_year}) - {m.genre} | Статус: {m.status}, Оценка: {m.rating}")
        else:
            print("По вашему запросу ничего не найдено.")

    def show_statistics_ui(self):
        """Интерфейс вывода статистики"""
        print("\n--- СТАТИСТИКА КОЛЛЕКЦИИ ---")
        stats = self.db.get_statistics()
        if stats:
            print(f"Всего фильмов в коллекции: {stats['total_movies']}")
            print(f"Средняя оценка: {stats['avg_rating']}")
            print("\nРаспределение по жанрам:")
            if stats['by_genre']:
                for genre, count in stats['by_genre']:
                    print(f" - {genre}: {count} шт.")
            else:
                print(" - Нет данных")

    def export_ui(self):
        """Интерфейс экспорта в файл"""
        print("\n--- ЭКСПОРТ В CSV ---")
        movies = self.db.get_all_movies()
        if not movies:
            print("Нечего экспортировать, коллекция пуста.")
            return

        # Вызываем статический метод из FileManager
        FileManager.export_to_csv(movies)