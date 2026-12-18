from datetime import date, datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from config import Config
from database import db
from models import Task
from planner_service import build_weekend_plan, get_week_summary

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        today = date.today()
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
        tasks = Task.query.filter(Task.scheduled_date.between(start, end)).order_by(
            Task.scheduled_date, Task.start_time
        ).all()
        return render_template("index.html", tasks=tasks, today=today,
                               summary=get_week_summary(tasks))

    @app.post("/tasks")
    def add_task():
        title = request.form.get("title", "").strip()
        if not title:
            flash("Please enter a task title.", "error")
            return redirect(url_for("index"))
        try:
            scheduled = date.fromisoformat(request.form.get("scheduled_date", date.today().isoformat()))
            duration = max(15, min(600, int(request.form.get("duration_minutes", 60))))
        except (ValueError, TypeError):
            flash("Please check the date and duration.", "error")
            return redirect(url_for("index"))
        task = Task(
            title=title,
            description=request.form.get("description", "").strip(),
            category=request.form.get("category", "Personal"),
            priority=request.form.get("priority", "Medium"),
            scheduled_date=scheduled,
            start_time=request.form.get("start_time") or None,
            duration_minutes=duration,
        )
        db.session.add(task)
        db.session.commit()
        flash("Task added to your planner.", "success")
        return redirect(url_for("index"))

    @app.post("/tasks/<int:task_id>/toggle")
    def toggle_task(task_id):
        task = Task.query.get_or_404(task_id)
        task.completed = not task.completed
        task.completed_at = datetime.utcnow() if task.completed else None
        db.session.commit()
        return redirect(url_for("index"))

    @app.post("/tasks/<int:task_id>/delete")
    def delete_task(task_id):
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        flash("Task deleted.", "success")
        return redirect(url_for("index"))

    @app.post("/plan/suggest")
    def suggest_plan():
        try:
            raw_date = request.form.get("weekend_date") or date.today().isoformat()
            target = date.fromisoformat(raw_date)
        except ValueError:
            flash("Please choose a valid date.", "error")
            return redirect(url_for("index"))
        suggestions = build_weekend_plan(target)
        for item in suggestions:
            db.session.add(Task(**item))
        db.session.commit()
        flash(f"Added {len(suggestions)} suggested weekend activities.", "success")
        return redirect(url_for("index"))

    @app.get("/api/summary")
    def api_summary():
        tasks = Task.query.all()
        return jsonify(get_week_summary(tasks))

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"], host="127.0.0.1", port=5000)
