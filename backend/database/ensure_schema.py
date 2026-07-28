"""Ensure required columns exist in the target database.

Run this script with the same `DATABASE_URL` used by the app. It will
add the `hashed_password` column to the `users` table if it doesn't exist.
"""
from sqlalchemy import inspect, text
from database.database import engine


def ensure_hashed_password_column():
    inspector = inspect(engine)
    if 'users' not in inspector.get_table_names():
        print("'users' table does not exist — create it first (e.g. run init_db.py)")
        return

    cols = [c['name'] for c in inspector.get_columns('users')]
    if 'hashed_password' in cols:
        print("Column 'hashed_password' already exists on 'users'.")
        return

    # Add the column as TEXT and nullable so adding doesn't block existing rows.
    with engine.begin() as conn:
        print("Adding 'hashed_password' column to 'users' table...")
        conn.execute(text('ALTER TABLE users ADD COLUMN hashed_password TEXT'))
    print("Done — 'hashed_password' column added.")


if __name__ == '__main__':
    ensure_hashed_password_column()
