"""WebSocket manager for real-time updates."""

import asyncio
import json
from typing import Dict, Set, List
from datetime import datetime
from loguru import logger

from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self):
        # task_id -> set of websockets
        self._task_connections: Dict[str, Set[WebSocket]] = {}
        # websocket -> task_id (for cleanup)
        self._socket_tasks: Dict[WebSocket, str] = {}

    async def connect(self, websocket: WebSocket, task_id: str = None):
        """Accept a new WebSocket connection."""
        await websocket.accept()

        if task_id:
            if task_id not in self._task_connections:
                self._task_connections[task_id] = set()
            self._task_connections[task_id].add(websocket)
            self._socket_tasks[websocket] = task_id
            logger.info(f"WebSocket connected for task: {task_id}")

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        task_id = self._socket_tasks.pop(websocket, None)
        if task_id and task_id in self._task_connections:
            self._task_connections[task_id].discard(websocket)
            if not self._task_connections[task_id]:
                del self._task_connections[task_id]
            logger.info(f"WebSocket disconnected from task: {task_id}")

    async def send_to_task(self, task_id: str, message: dict):
        """Send message to all connections tracking a specific task."""
        if task_id not in self._task_connections:
            return

        message_json = json.dumps(message)
        disconnected = set()

        for websocket in self._task_connections[task_id]:
            try:
                await websocket.send_text(message_json)
            except Exception as e:
                logger.warning(f"Failed to send to websocket: {e}")
                disconnected.add(websocket)

        # Clean up disconnected sockets
        for ws in disconnected:
            self.disconnect(ws)

    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        message_json = json.dumps(message)
        all_sockets = set()

        for task_sockets in self._task_connections.values():
            all_sockets.update(task_sockets)

        for websocket in all_sockets:
            try:
                await websocket.send_text(message_json)
            except Exception as e:
                logger.warning(f"Failed to broadcast: {e}")

    def get_listeners_count(self, task_id: str) -> int:
        """Get number of listeners for a task."""
        return len(self._task_connections.get(task_id, set()))


# Global connection manager
manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, task_id: str = None):
    """WebSocket endpoint for real-time task updates."""
    await manager.connect(websocket, task_id)
    try:
        while True:
            # Keep connection alive, wait for messages (e.g., ping/pong)
            data = await websocket.receive_text()
            message = json.loads(data)

            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info(f"WebSocket disconnected: {task_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


class TaskProgressTracker:
    """Tracks and broadcasts task progress."""

    def __init__(self):
        self._callbacks: Dict[str, List[asyncio.Queue]] = {}

    async def publish_progress(self, task_id: str, progress: dict):
        """Publish progress update for a task."""
        message = {
            "type": "progress",
            "task_id": task_id,
            "data": progress,
            "timestamp": datetime.utcnow().isoformat(),
        }
        await manager.send_to_task(task_id, message)

    async def publish_status_change(
        self,
        task_id: str,
        status: str,
        message: str = None
    ):
        """Publish status change for a task."""
        data = {
            "status": status,
            "message": message,
        }
        await self.publish_progress(task_id, {"status_change": data})


# Global progress tracker
progress_tracker = TaskProgressTracker()