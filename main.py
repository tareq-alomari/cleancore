import sys
from src.utils.platform import get_platform
from src.core.engine import Engine
from src.ui.main_window import MainWindow


def main():
    platform = get_platform()
    engine = Engine(platform)

    if "--cli" in sys.argv:
        from cli import run_cli
        run_cli(engine)
    else:
        app = MainWindow(engine)
        app.run()


if __name__ == "__main__":
    main()
