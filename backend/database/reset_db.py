"""Reset the database schema by dropping all tables and recreating them.

This is destructive. The script requires the `--yes` flag and an interactive
confirmation typing DROP to proceed.

Usage:
  python reset_db.py --yes

It uses the same `DATABASE_URL` that the app uses (dotenv / env var).
"""
import os
import sys
from dotenv import load_dotenv
import argparse

# When running the script directly (python database/reset_db.py) the
# script directory becomes sys.path[0], which can make package imports
# like `from database.database import ...` fail. Insert the project
# root into sys.path so `database` package resolves correctly.
SCRIPT_DIR = os.path.dirname(__file__)
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.database import engine, Base
from sqlalchemy import text


load_dotenv()


def main() -> None:
    parser = argparse.ArgumentParser(description="Drop all tables and recreate schema")
    parser.add_argument("--yes", action="store_true", help="Proceed with destructive reset")
    args = parser.parse_args()

    print("Target database:", engine.url)

    if not args.yes:
        print("Dry run. To actually perform the reset pass --yes")
        return

    confirm = input("This will DROP ALL TABLES. Type DROP to continue: ")
    if confirm != "DROP":
        print("Aborted by user.")
        return

    try:
        # Ensure models are imported so they register with Base.metadata
        import database.models  # noqa: F401

        # Show what metadata knows about tables before attempting to create
        print("Base.metadata tables before create_all():", list(Base.metadata.tables.keys()))

        with engine.begin() as conn:
            # For PostgreSQL, dropping tables individually may fail due to
            # dependent objects. Use DROP SCHEMA public CASCADE; CREATE SCHEMA public;
            if engine.dialect.name == "postgresql":
                print("Detected Postgres — dropping schema public CASCADE...")
                conn.execute(text("DROP SCHEMA public CASCADE"))
                conn.execute(text("CREATE SCHEMA public"))
            else:
                print("Dropping all tables...")
                Base.metadata.drop_all(bind=engine)

            print("Creating tables...")
            Base.metadata.create_all(bind=engine)

        # Debug: what does metadata contain after create_all?
        print("Base.metadata tables after create_all():", list(Base.metadata.tables.keys()))

        # Print columns for users table to verify
        from sqlalchemy import inspect
        inspector = inspect(engine)
        if 'users' in inspector.get_table_names():
            cols = [c['name'] for c in inspector.get_columns('users')]
            print("'users' table columns:", cols)
        else:
            print("'users' table not found after create_all().")

        print("Database reset complete.")
    except Exception as exc:
        print("Error during reset:", exc)


if __name__ == "__main__":
    main()
