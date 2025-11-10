const express = require("express");
const cors = require("cors");
const app = express();

app.use(cors());
app.use(express.json());

let tasks = [];
let idCounter = 1;

app.get("/tasks", (req, res) => res.json(tasks));

app.post("/tasks", (req, res) => {
  const task = { id: idCounter++, completed: false, ...req.body };
  tasks.push(task);
  res.status(201).json(task);
});

app.put("/tasks/:id", (req, res) => {
  const id = parseInt(req.params.id);
  tasks = tasks.map((t) => (t.id === id ? { ...t, ...req.body } : t));
  res.json({ message: "Updated" });
});

app.delete("/tasks/:id", (req, res) => {
  const id = parseInt(req.params.id);
  tasks = tasks.filter((t) => t.id !== id);
  res.json({ message: "Deleted" });
});

app.listen(5000, () => console.log("✅ Server running on port 5000"));
