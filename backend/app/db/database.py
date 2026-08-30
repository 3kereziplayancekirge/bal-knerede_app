from psycopg import connect
from psycopg.rows import dict_row
from app.core.config import DATABASE_URL


def get_connection():
    return connect(DATABASE_URL, row_factory=dict_row)
