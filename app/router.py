from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from .database import get_db
from .models import TodoCreate, TodoResponse, TodoStatus, TodoUpdate

router = APIRouter(prefix="/api/todos", tags=["todos"])


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_dict(row) -> dict:
    return dict(row)


# ── GET /api/todos ────────────────────────────────────────────────────────────

@router.get("/", response_model=List[TodoResponse])
def list_todos(status: Optional[TodoStatus] = Query(default=None)):
    with get_db() as conn:
        if status is None:
            rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM todos WHERE status = ? ORDER BY id", (status.value,)
            ).fetchall()
    return [_row_to_dict(r) for r in rows]


# ── GET /api/todos/{id} ───────────────────────────────────────────────────────

@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")
    return _row_to_dict(row)


# ── POST /api/todos ───────────────────────────────────────────────────────────

@router.post("/", response_model=TodoResponse, status_code=201)
def create_todo(payload: TodoCreate):
    now = _now()
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO todos (title, description, status, created_at, updated_at)
            VALUES (?, ?, 'pending', ?, ?)
            """,
            (payload.title, payload.description, now, now),
        )
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return _row_to_dict(row)


# ── PATCH /api/todos/{id} ─────────────────────────────────────────────────────

@router.patch("/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, payload: TodoUpdate):
    if payload.model_fields_set == set():
        raise HTTPException(status_code=422, detail="No fields provided for update")

    with get_db() as conn:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")

        current = _row_to_dict(row)
        title = payload.title if payload.title is not None else current["title"]
        description = payload.description if "description" in payload.model_fields_set else current["description"]
        old_status = current["status"]
        status = payload.status.value if payload.status is not None else old_status

        if status == "done" and old_status != "done":
            completed_at = _now()
        elif status == "pending" and old_status == "done":
            completed_at = None
        else:
            completed_at = current.get("completed_at")

        conn.execute(
            """
            UPDATE todos
            SET title = ?, description = ?, status = ?, updated_at = ?, completed_at = ?
            WHERE id = ?
            """,
            (title, description, status, _now(), completed_at, todo_id),
        )
        updated = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()

    return _row_to_dict(updated)


# ── DELETE /api/todos/{id} ────────────────────────────────────────────────────

@router.delete("/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT id FROM todos WHERE id = ?", (todo_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail=f"Todo {todo_id} not found")
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
