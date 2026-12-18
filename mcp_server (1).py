"""
Weekend Planner MCP server.

Run with: python mcp_server.py
Configure DATABASE_URL in .env to point at the same database as the Flask app.
"""
from datetime import date
from mcp.server.fastmcp import FastMCP
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy import Integer, String, Text, Date, Boolean

from config import Config

mcp = FastMCP("weekend-planner")
engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

class MCPTask(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(40), default="Personal")
    priority: Mapped[str] = mapped_column(String(20), default="Medium")
    scheduled_date: Mapped[date] = mapped_column(Date)
    start_time: Mapped[str | None] = mapped_column(String(5), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)

@mcp.tool()
def list_tasks(start_date: str | None = None, end_date: str | None = None, include_completed: bool = True) -> list[dict]:
    """List planner tasks, optionally filtered by ISO dates (YYYY-MM-DD)."""
    stmt = select(MCPTask)
    if start_date:
        stmt = stmt.where(MCPTask.scheduled_date >= date.fromisoformat(start_date))
    if end_date:
        stmt = stmt.where(MCPTask.scheduled_date <= date.fromisoformat(end_date))
    if not include_completed:
        stmt = stmt.where(MCPTask.completed.is_(False))
    stmt = stmt.order_by(MCPTask.scheduled_date, MCPTask.start_time)
    with SessionLocal() as session:
        rows = session.scalars(stmt).all()
        return [{"id": x.id, "title": x.title, "description": x.description,
                 "category": x.category, "priority": x.priority,
                 "scheduled_date": x.scheduled_date.isoformat(),
                 "start_time": x.start_time, "duration_minutes": x.duration_minutes,
                 "completed": x.completed} for x in rows]

@mcp.tool()
def create_task(title: str, scheduled_date: str, description: str = "",
                category: str = "Personal", priority: str = "Medium",
                start_time: str | None = None, duration_minutes: int = 60) -> dict:
    """Create a task. Date must use YYYY-MM-DD; duration must be 15–600 minutes."""
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Title cannot be empty.")
    if priority not in {"Low", "Medium", "High"}:
        raise ValueError("Priority must be Low, Medium, or High.")
    if not 15 <= duration_minutes <= 600:
        raise ValueError("Duration must be between 15 and 600 minutes.")
    with SessionLocal() as session:
        item = MCPTask(title=clean_title, scheduled_date=date.fromisoformat(scheduled_date),
                       description=description, category=category, priority=priority,
                       start_time=start_time, duration_minutes=duration_minutes)
        session.add(item)
        session.commit()
        session.refresh(item)
        return {"id": item.id, "title": item.title, "scheduled_date": item.scheduled_date.isoformat()}

@mcp.tool()
def complete_task(task_id: int) -> dict:
    """Mark a task as completed."""
    with SessionLocal() as session:
        item = session.get(MCPTask, task_id)
        if item is None:
            raise ValueError(f"Task {task_id} was not found.")
        item.completed = True
        session.commit()
        return {"id": item.id, "title": item.title, "completed": True}

@mcp.tool()
def weekend_summary() -> dict:
    """Return task counts and planned hours for the current Saturday and Sunday."""
    today = date.today()
    saturday = today + __import__("datetime").timedelta(days=(5 - today.weekday()) % 7)
    sunday = saturday + __import__("datetime").timedelta(days=1)
    with SessionLocal() as session:
        rows = session.scalars(select(MCPTask).where(
            MCPTask.scheduled_date.between(saturday, sunday)
        )).all()
        total = len(rows)
        done = sum(1 for x in rows if x.completed)
        minutes = sum(x.duration_minutes for x in rows)
        return {"start_date": saturday.isoformat(), "end_date": sunday.isoformat(),
                "total": total, "completed": done, "remaining": total-done,
                "planned_hours": round(minutes/60, 1)}

if __name__ == "__main__":
    mcp.run()
