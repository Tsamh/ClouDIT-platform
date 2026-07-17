"""
Adaptateur technique : acces PostgreSQL.

Fournit des connexions courtes (une par operation) via un context manager qui
commit en cas de succes et rollback en cas d'erreur. Ce choix simple evite les
problemes d'etat partage entre "greenlets" eventlet. Pour une charge de production,
on remplacerait par un pool (psycopg2.pool) + psycogreen sans toucher aux depots.
"""

from __future__ import annotations

from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor


class PostgresDatabase:
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn

    @contextmanager
    def connection(self):
        conn = psycopg2.connect(self.dsn)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @contextmanager
    def cursor(self):
        """Curseur renvoyant des dictionnaires (colonne -> valeur)."""
        with self.connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                yield cur
