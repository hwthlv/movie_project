import csv

class FileManager:
    @staticmethod
    def export_to_csv(movies, filename="reports/movies_report.csv"):
        try:
            with open(filename, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["ID", "Название", "Год", "Жанр", "Режиссер", "Статус", "Оценка"])
                for m in movies:
                    writer.writerow([m.id, m.title, m.release_year, m.genre, m.director, m.status, m.rating])
            print(f"Отчет сохранен в {filename}")
        except Exception as e:
            print(f"Ошибка при сохранении файла: {e}")