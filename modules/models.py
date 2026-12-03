class Movie:
    def __init__(self, title, release_year, genre, director, status='planned', rating=None, note=None, id=None):
        self.id = id
        self.title = title
        self.release_year = release_year
        self.genre = genre
        self.director = director
        self.status = status
        self.rating = rating
        self.note = note

    def __str__(self):
        return f"[{self.id}] {self.title} ({self.release_year}) - {self.genre}, реж. {self.director} | Статус: {self.status}, Оценка: {self.rating}"