from database import koneksi
from views.console_view import ConsoleView
from controllers.po_controller import POController


def main():
    db = koneksi()
    try:
        POController(db, ConsoleView()).jalankan()
    finally:
        db.close()


if __name__ == "__main__":
    main()
