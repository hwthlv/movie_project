from modules.database import DatabaseManager
from modules.menu_ui import Menu

if __name__ == "__main__":
    db = DatabaseManager()
    app = Menu(db)
    app.run()