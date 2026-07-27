from flask import Flask, render_template, redirect, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(250), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    priority = db.Column(db.String(20), default="Normal")
    created_at = db.Column(db.DateTime)
    due_date = db.Column(db.Date)


with app.app_context():
    db.create_all()


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":
        task_title = request.form["title"]

        new_task = Todo(title=task_title)

        db.session.add(new_task)
        db.session.commit()

        return redirect("/")

    filter_name = request.args.get("filter", "all")

    if filter_name == "active":
        tasks = db.session.execute(
            db.select(Todo).where(Todo.completed.is_(False))
        ).scalars().all()

    elif filter_name == "completed":
        tasks = db.session.execute(
            db.select(Todo).where(Todo.completed.is_(True))
        ).scalars().all()

    else:
        tasks = db.session.execute(
            db.select(Todo)
        ).scalars().all()

    all_tasks = db.session.execute(
            db.select(Todo)
        ).scalars().all()

    total_tasks = len(all_tasks)

    completed_tasks = sum(
        1 for task in all_tasks if task.completed
    )

    return render_template(
        "index.html",
        tasks=tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        filter_name=filter_name,
    )


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    task = db.get_or_404(Todo, task_id)

    task.completed = not task.completed

    db.session.commit()

    return redirect("/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    task = db.get_or_404(Todo, task_id)

    db.session.delete(task)
    db.session.commit()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)



