// src/components/RegisterForm.jsx
import React, { useState } from "react";
import { useAuth } from "../AuthContext";

export default function RegisterForm() {
  const { register } = useAuth();
  const [form, setForm] = useState({
    username: "",
    email: "",
    first_name: "",
    last_name: "",
    password: "",
    role: "user", // por defecto
  });
  const [error, setError] = useState(null);
  const [ok, setOk] = useState(false);
  const [loading, setLoading] = useState(false);

  function handleChange(e) {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setOk(false);
    setLoading(true);

    try {
      await register(form);
      setOk(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2>Registro</h2>

      {error && <div className="alert error">{error}</div>}
      {ok && (
        <div className="alert success">
          Usuario creado correctamente. Ahora puedes iniciar sesión.
        </div>
      )}

      <label>
        Usuario
        <input
          name="username"
          value={form.username}
          onChange={handleChange}
          required
        />
      </label>

      <label>
        Email
        <input
          type="email"
          name="email"
          value={form.email}
          onChange={handleChange}
          required
        />
      </label>

      <label>
        Nombre
        <input
          name="first_name"
          value={form.first_name}
          onChange={handleChange}
          required
        />
      </label>

      <label>
        Apellidos
        <input
          name="last_name"
          value={form.last_name}
          onChange={handleChange}
          required
        />
      </label>

      <label>
        Contraseña
        <input
          type="password"
          name="password"
          value={form.password}
          onChange={handleChange}
          required
        />
      </label>

      <label>
        Rol
        <select name="role" value={form.role} onChange={handleChange}>
          <option value="user">Usuario</option>
          <option value="admin">Admin</option>
        </select>
      </label>

      <button type="submit" disabled={loading}>
        {loading ? "Creando..." : "Crear cuenta"}
      </button>
    </form>
  );
}
