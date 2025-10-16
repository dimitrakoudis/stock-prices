import os


def a():
    return os.getenv("DATABASE_HOST", "a")
