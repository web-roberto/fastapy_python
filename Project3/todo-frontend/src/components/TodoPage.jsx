// src/components/TodoPage.jsx
import React, { useEffect, useState } from "react";
import { useAuth } from "../AuthContext";
import { createTodo, deleteTodo, getTodos, updateTodo } from "../api";

const emptyTodo = {
  title: "",
  description: "",
  priority: 1,
  complete: false,
};

export default function TodoPage() {
  const { token, username, logout } = useAuth();
  const [todos, setTodos] = useState([]);
  const [form, setForm] = useState(emptyTodo);
  const [loading, setLoading] = useState(false);
  const [loadingList, setLoadingList] = useState(true);
  const [error, setError] = useState(null);

  async function loadTodos() {
    setLoadingList(true);
    setError(null);
    try {
      const data = await getTodos(token);
      setTodos(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoadingList(false);
    }
  }

  useEffect(() => {
    if (token) {
      loadTodos();
    }
  }, [token]);

  function handleChange(e) {
    const { name, value, type, checked } = e.target;
    setForm((f) => ({
      ...f,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const payload = {
        title: form.title,
        description: form.description,
        priority: Number(form.priority),
        complete: !!form.complete,
      };
      await createTodo(token, payload);
      setForm(emptyTodo);
      await loadTodos();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleToggleComplete(todo) {
    try {
      await updateTodo(token, {
        ...todo,
        complete: !todo.complete,
      });
      await loadTodos();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(id) {
    if (!window.confirm("¿Seguro que quieres borrar este todo?")) return;
    try {
      await deleteTodo(token, id);
      setTodos((current) => current.filter((t) => t.id !== id));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="layout">
      <header className="header">
        <div>
          <h1>TodoApp</h1>
          <p>Hola, <strong>{username}</strong></p>
        </div>
        <button className="secondary" onClick={logout}>
          Cerrar sesión
        </button>
      </header>

      <main className="grid">
        <section>
          <h2>Mis tareas</h2>
          {error && <div className="alert error">{error}</div>}

          {loadingList ? (
            <p>Cargando tareas...</p>
          ) : todos.length === 0 ? (
            <p>No hay tareas todavía.</p>
          ) : (
            <ul className="todo-list">
              {todos.map((todo) => (
                <li
                  key={todo.id}
                  className={`todo-item ${
                    todo.complete ? "todo-complete" : ""
                  }`}
                >
                  <div>
                    <div className="todo-title">
                      {todo.title}{" "}
                      <span className="badge">
                        Prioridad {todo.priority}
                      </span>
                    </div>
                    <div className="todo-desc">{todo.description}</div>
                  </div>
                  <div className="todo-actions">
                    <button
                      onClick={() => handleToggleComplete(todo)}
                      className="secondary"
                    >
                      {todo.complete ? "Marcar como pendiente" : "Completar"}
                    </button>
                    <button
                      onClick={() => handleDelete(todo.id)}
                      className="danger"
                    >
                      Borrar
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section>
          <h2>Nueva tarea</h2>
          <form className="card" onSubmit={handleSubmit}>
            <label>
              Título
              <input
                name="title"
                value={form.title}
                onChange={handleChange}
                required
                minLength={3}
              />
            </label>

            <label>
              Descripción
              <textarea
                name="description"
                value={form.description}
                onChange={handleChange}
                rows={3}
                required
              />
            </label>

            <label>
              Prioridad (1–5)
              <input
                type="number"
                name="priority"
                value={form.priority}
                onChange={handleChange}
                min={1}
                max={5}
                required
              />
            </label>

            <label className="checkbox">
              <input
                type="checkbox"
                name="complete"
                checked={form.complete}
                onChange={handleChange}
              />
              ¿Ya está completada?
            </label>

            <button type="submit" disabled={loading}>
              {loading ? "Guardando..." : "Crear todo"}
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}
