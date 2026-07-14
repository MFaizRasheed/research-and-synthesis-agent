"""Database models and connection for PostgreSQL."""

from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum
import json

from pydantic import BaseModel
from loguru import logger

from src.config.settings import settings


class TaskStatus(str, Enum):
    """Task status enum."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskModel(BaseModel):
    """Task database model."""
    task_id: str
    topic: str
    style_guide: str
    fetch_full_content: bool
    search_provider: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class Database:
    """PostgreSQL database connection and operations."""

    def __init__(self):
        self._conn = None
        self._pool = None

    def _get_connection_string(self) -> str:
        """Build PostgreSQL connection string from settings."""
        host = getattr(settings, 'DB_HOST', 'localhost')
        port = getattr(settings, 'DB_PORT', 5432)
        user = getattr(settings, 'DB_USER', 'postgres')
        password = getattr(settings, 'DB_PASSWORD', '')
        database = getattr(settings, 'DB_NAME', 'research_agent')

        return f"postgresql://{user}:{password}@{host}:{port}/{database}"

    def connect(self):
        """Initialize database connection."""
        try:
            import asyncpg
            import asyncio

            conn_str = self._get_connection_string()
            logger.info(f"Connecting to PostgreSQL: {host}...")

            # Note: In production, use connection pooling
            self._conn = asyncio.get_event_loop().run_until_complete(
                asyncpg.connect(conn_str)
            )
            logger.info("PostgreSQL connected successfully")
            return True
        except ImportError:
            logger.warning("asyncpg not installed. Install: pip install asyncpg")
            return False
        except Exception as e:
            logger.warning(f"Could not connect to PostgreSQL: {e}")
            return False

    def is_connected(self) -> bool:
        """Check if database is connected."""
        return self._conn is not None

    async def create_tables(self):
        """Create required tables if they don't exist."""
        if not self._conn:
            return

        await self._conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                task_id VARCHAR(255) PRIMARY KEY,
                topic TEXT NOT NULL,
                style_guide VARCHAR(50) NOT NULL,
                fetch_full_content BOOLEAN DEFAULT FALSE,
                search_provider VARCHAR(50) NOT NULL,
                status VARCHAR(50) NOT NULL DEFAULT 'pending',
                created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                completed_at TIMESTAMP,
                result JSONB,
                error TEXT
            )
        """)

        await self._conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                hashed_password VARCHAR(255) NOT NULL,
                api_key VARCHAR(255) UNIQUE,
                created_at TIMESTAMP NOT NULL DEFAULT NOW(),
                is_active BOOLEAN DEFAULT TRUE
            )
        """)

        logger.info("Database tables created")

    async def create_task(self, task: TaskModel):
        """Create a new task."""
        if not self._conn:
            return

        await self._conn.execute(
            """
            INSERT INTO tasks (task_id, topic, style_guide, fetch_full_content,
                            search_provider, status, created_at, result, error)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            """,
            task.task_id,
            task.topic,
            task.style_guide,
            task.fetch_full_content,
            task.search_provider,
            task.status,
            task.created_at,
            json.dumps(task.result) if task.result else None,
            task.error,
        )

    async def get_task(self, task_id: str) -> Optional[TaskModel]:
        """Get a task by ID."""
        if not self._conn:
            return None

        row = await self._conn.fetchrow(
            "SELECT * FROM tasks WHERE task_id = $1",
            task_id
        )

        if row:
            return TaskModel(
                task_id=row['task_id'],
                topic=row['topic'],
                style_guide=row['style_guide'],
                fetch_full_content=row['fetch_full_content'],
                search_provider=row['search_provider'],
                status=row['status'],
                created_at=row['created_at'],
                completed_at=row['completed_at'],
                result=json.loads(row['result']) if row['result'] else None,
                error=row['error'],
            )
        return None

    async def update_task(self, task_id: str, updates: Dict[str, Any]):
        """Update a task."""
        if not self._conn:
            return

        set_clauses = []
        params = []
        param_idx = 1

        for key, value in updates.items():
            if key == 'result':
                set_clauses.append(f"result = ${param_idx}")
                params.append(json.dumps(value))
            else:
                set_clauses.append(f"{key} = ${param_idx}")
                params.append(value)
            param_idx += 1

        params.append(task_id)

        query = f"""
            UPDATE tasks
            SET {', '.join(set_clauses)}
            WHERE task_id = ${param_idx}
        """

        await self._conn.execute(query, *params)

    async def delete_task(self, task_id: str):
        """Delete a task."""
        if not self._conn:
            return

        await self._conn.execute(
            "DELETE FROM tasks WHERE task_id = $1",
            task_id
        )

    async def list_tasks(self, limit: int = 100, offset: int = 0) -> List[TaskModel]:
        """List tasks with pagination."""
        if not self._conn:
            return []

        rows = await self._conn.fetch(
            "SELECT * FROM tasks ORDER BY created_at DESC LIMIT $1 OFFSET $2",
            limit, offset
        )

        return [
            TaskModel(
                task_id=row['task_id'],
                topic=row['topic'],
                style_guide=row['style_guide'],
                fetch_full_content=row['fetch_full_content'],
                search_provider=row['search_provider'],
                status=row['status'],
                created_at=row['created_at'],
                completed_at=row['completed_at'],
                result=json.loads(row['result']) if row['result'] else None,
                error=row['error'],
            )
            for row in rows
        ]

    async def close(self):
        """Close database connection."""
        if self._conn:
            await self._conn.close()
            logger.info("PostgreSQL connection closed")


# Global database instance
db = Database()


def init_database():
    """Initialize database on startup."""
    if db.connect():
        import asyncio
        asyncio.get_event_loop().run_until_complete(db.create_tables())
    return db.is_connected()