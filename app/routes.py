import os

from flask import Blueprint, jsonify, request
from app import db
from app.models import Task

main = Blueprint("main", __name__)


# Health Check
@main.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "application": "TaskFlow",
        "version": "1.0.0",
        "hostname": os.getenv("HOSTNAME", "unknown")
    }), 200


# Home
@main.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to TaskFlow API"
    }), 200


# Get all tasks
@main.route("/api/tasks", methods=["GET"])
def get_tasks():
    tasks = Task.query.all()

    return jsonify([
        task.to_dict() for task in tasks
    ]), 200


# Get one task
@main.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({"error": "Task not found"}), 404

    return jsonify(task.to_dict()), 200


# Create a task
@main.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be JSON"}), 400

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    priority = data.get("priority", "medium")

    if priority not in ["low", "medium", "high"]:
        return jsonify({
            "error": "Priority must be low, medium, or high"
        }), 400

    task = Task(
        title=title.strip(),
        description=data.get("description"),
        completed=False,
        priority=priority
    )

    db.session.add(task)
    db.session.commit()

    return jsonify(task.to_dict()), 201


# Update a task
@main.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be JSON"}), 400

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return jsonify({"error": "Title cannot be empty"}), 400
        task.title = data["title"].strip()

    if "description" in data:
        task.description = data["description"]

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return jsonify({"error": "Completed must be true or false"}), 400
        task.completed = data["completed"]

    if "priority" in data:
        if data["priority"] not in ["low", "medium", "high"]:
            return jsonify({
                "error": "Priority must be low, medium, or high"
            }), 400

        task.priority = data["priority"]

    db.session.commit()

    return jsonify(task.to_dict()), 200


# Delete a task
@main.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = db.session.get(Task, task_id)

    if task is None:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()

    return jsonify({
        "message": "Task deleted successfully"
    }), 200