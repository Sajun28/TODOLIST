import React, { useState, useEffect } from "react";
import { PieChart, Pie, Cell, Tooltip } from "recharts";
import "./App.css";

function App() {
  const [tasks, setTasks] = useState([]);
  const [form, setForm] = useState({
    task: "",
    description: "",
    priority: "Medium",
    due_date: "",
    category: "General",
  });
  const [editId, setEditId] = useState(null);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");

  // Fetch tasks
  useEffect(() => {
    let url = "http://localhost:5000/tasks";
    const params = [];
    if (search) params.push(`search=${search}`);
    if (filter !== "all") params.push(`completed=${filter === "completed"}`);
    if (params.length) url += `?${params.join("&")}`;

    fetch(url)
      .then((res) => res.json())
      .then(setTasks);
  }, [search, filter]);

  // Handle input change
  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  // Add or edit task
  const handleAddOrEdit = async () => {
    if (editId == null) {
      await fetch("http://localhost:5000/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
    } else {
      await fetch(`http://localhost:5000/tasks/${editId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      setEditId(null);
    }
    setForm({
      task: "",
      description: "",
      priority: "Medium",
      due_date: "",
      category: "General",
    });
    setSearch("");
    setFilter("all");
  };

  // Toggle complete
  const toggleComplete = async (id, completed) => {
    await fetch(`http://localhost:5000/tasks/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ completed: !completed }),
    });
    setTasks(tasks.map((t) => (t.id === id ? { ...t, completed: !completed } : t)));
  };

  // Delete
  const deleteTask = async (id) => {
    await fetch(`http://localhost:5000/tasks/${id}`, { method: "DELETE" });
    setTasks(tasks.filter((t) => t.id !== id));
  };

  // Edit mode
  const startEdit = (task) => {
    setEditId(task.id);
    setForm({
      task: task.task,
      description: task.description,
      priority: task.priority,
      due_date: task.due_date,
      category: task.category,
    });
  };

  // Chart data
  const chartData = [
    { name: "Completed", value: tasks.filter((t) => t.completed).length },
    { name: "Pending", value: tasks.filter((t) => !t.completed).length },
  ];

  return (
    <div className="container">
      <h1>📋 ToDo Dashboard</h1>

      {/* Search + Filters */}
      <div className="toolbar">
        <input
          placeholder="Search task..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="all">All</option>
          <option value="completed">Completed</option>
          <option value="pending">Pending</option>
        </select>
      </div>

      {/* Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleAddOrEdit();
        }}
        className="form"
      >
        <input
          name="task"
          value={form.task}
          onChange={handleChange}
          placeholder="Task name"
          required
        />
        <input
          name="description"
          value={form.description}
          onChange={handleChange}
          placeholder="Description"
        />
        <select name="priority" value={form.priority} onChange={handleChange}>
          <option>Low</option>
          <option>Medium</option>
          <option>High</option>
        </select>
        <select name="category" value={form.category} onChange={handleChange}>
          <option>Work</option>
          <option>Personal</option>
          <option>Urgent</option>
          <option>General</option>
        </select>
        <input
          type="date"
          name="due_date"
          value={form.due_date}
          onChange={handleChange}
        />
        <button type="submit">{editId ? "Update" : "Add Task"}</button>
      </form>

      {/* Task List */}
      <div className="tasks">
        {tasks.map((t) => (
          <div key={t.id} className={`task ${t.completed ? "completed" : ""}`}>
            <div className="task-info">
              <strong>{t.task}</strong> <span className={`badge ${t.priority.toLowerCase()}`}>{t.priority}</span>
              <br />
              <em>{t.category}</em> | Due: {t.due_date || "N/A"} | {t.time}
              <br />
              <small>{t.description}</small>
            </div>
            <div className="task-actions">
              <input
                type="checkbox"
                checked={!!t.completed}
                onChange={() => toggleComplete(t.id, t.completed)}
              />
              <button onClick={() => startEdit(t)}>Edit</button>
              <button onClick={() => deleteTask(t.id)}>Delete</button>
            </div>
          </div>
        ))}
      </div>

      {/* Analytics */}
      <div className="analytics">
        <h3>📈 Task Analytics</h3>
        <PieChart width={250} height={200}>
          <Pie dataKey="value" data={chartData} cx="50%" cy="50%" outerRadius={80} label>
            <Cell fill="#4caf50" />
            <Cell fill="#ff9800" />
          </Pie>
          <Tooltip />
        </PieChart>
        <p>Completed: {chartData[0].value}</p>
        <p>Pending: {chartData[1].value}</p>
      </div>
    </div>
  );
}

export default App;
