"""Database initialization and schema creation."""

import sqlite3
from pathlib import Path

from .config import settings
from .database import create_tables
from .logging import get_logger

logger = get_logger(__name__)


def init_database() -> None:
    """Initialize the database with schema and optimizations."""
    db_path = Path(settings.database_url.replace("sqlite:///", ""))

    # Ensure database directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Initializing database", extra={"db_path": str(db_path)})

    # Create tables using SQLAlchemy
    create_tables()

    # Apply SQLite-specific optimizations
    _apply_sqlite_optimizations(db_path)

    logger.info("Database initialization complete")


def _apply_sqlite_optimizations(db_path: Path) -> None:
    """Apply SQLite-specific optimizations for better performance."""
    conn = sqlite3.connect(str(db_path))

    try:
        # Enable WAL mode for better concurrent access
        conn.execute("PRAGMA journal_mode=WAL;")

        # Set synchronous mode to NORMAL for better performance
        conn.execute("PRAGMA synchronous=NORMAL;")

        # Enable foreign key constraints
        conn.execute("PRAGMA foreign_keys=ON;")

        # Set cache size (negative value = KB)
        conn.execute("PRAGMA cache_size=-64000;")  # 64MB

        # Enable temp store in memory
        conn.execute("PRAGMA temp_store=MEMORY;")

        conn.commit()

        logger.info("SQLite optimizations applied")

    except Exception as e:
        logger.error("Failed to apply SQLite optimizations", extra={"error": str(e)})
        raise
    finally:
        conn.close()


def reset_database() -> None:
    """Reset the database by dropping and recreating all tables."""
    from .database import drop_tables

    logger.warning("Resetting database - all data will be lost")

    drop_tables()
    init_database()

    logger.info("Database reset complete")


if __name__ == "__main__":
    # Allow running as a script
    init_database()
