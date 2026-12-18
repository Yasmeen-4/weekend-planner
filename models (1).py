from datetime import datetime, date
from database import db

class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    category = db.Column(db.String(40), default="Personal", nullable=False)
    priority = db.Column(db.String(20), default="Medium", nullable=False)
    scheduled_date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    start_time = db.Column(db.String(5), nullable=True)
    duration_minutes = db.Column(db.Integer, default=60, nullable=False)
    completed = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id, "title": self.title, "description": self.description,
            "category": self.category, "priority": self.priority,
            "scheduled_date": self.scheduled_date.isoformat(),
            "start_time": self.start_time, "duration_minutes": self.duration_minutes,
            "completed": self.completed,
        }
