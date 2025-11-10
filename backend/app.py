from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3, datetime

app = Flask(__name__)
CORS(app)

# ---------- Database Helper ----------
def get_db():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------- Create Table ----------
with get_db() as conn:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT,
        description TEXT,
        priority TEXT,
        category TEXT,
        due_date TEXT,
        completed BOOLEAN DEFAULT 0,
        time TEXT
    )""")

# ---------- Get All Tasks (with filters) ----------
@app.route('/tasks', methods=['GET'])
def get_tasks():
    search = request.args.get('search', '')
    completed = request.args.get('completed')
    query = "SELECT * FROM tasks WHERE (task LIKE ? OR description LIKE ?)"
    params = [f"%{search}%", f"%{search}%"]
    if completed in ['true', 'false']:
        query += " AND completed = ?"
        params.append(1 if completed == 'true' else 0)
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return jsonify([dict(r) for r in rows])

# ---------- Add New Task ----------
@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.get_json()
    with get_db() as conn:
        conn.execute("""
        INSERT INTO tasks (task, description, priority, category, due_date, time)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (data.get('task'), data.get('description'), data.get('priority'),
         data.get('category', 'General'), data.get('due_date'),
         datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
    return jsonify({'message': 'Task added successfully'})

# ---------- Update Task ----------
@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    fields = ['task', 'description', 'priority', 'category', 'due_date', 'completed']
    updates = [f"{f} = ?" for f in fields if f in data]
    values = [data[f] for f in fields if f in data]
    if not updates:
        return jsonify({'message': 'No changes'}), 400
    query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
    with get_db() as conn:
        conn.execute(query, values + [task_id])
        conn.commit()
    return jsonify({'message': 'Task updated successfully'})

# ---------- Delete Task ----------
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    with get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
    return jsonify({'message': 'Task deleted'})

if __name__ == '__main__':
    app.run(debug=True)

