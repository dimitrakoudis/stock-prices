import os
import sys
from pathlib import Path

from alembic.config import main
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv(Path(__file__).parent / ".env")

    base_dir = (
        Path(__file__).parent.parent.parent
        / "bases"
        / "stock_prices"
        / "db_migrations"
    )
    os.chdir(base_dir)

    main(argv=sys.argv[1:])
