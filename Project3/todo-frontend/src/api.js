// src/api.js
const API_URL = "http://localhost:8000";

function authHeaders(token) {
  return {
    Authorization: `Bearer ${token}`,
  };
}

// ---------- AUTH ----------

export async function registerUser(data) {
  const res = await fetch(`${API_URL}/auth/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(
      `Error al registrar usuario (${res.status}): ${errorText || "Desconocido"}`
    );
  }

  return res.json().catch(() => ({})); // por si el endpoint no devuelve body
}

export async function loginUser({ username, password }) {
  const body = new URLSearchParams();
  body.append("username", username);
  body.append("password", password);

  const res = await fetch(`${API_URL}/auth/token`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body,
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(
      `Error al iniciar sesión (${res.status}): ${
        errorText || "Credenciales incorrectas"
      }`
    );
  }

  return res.json(); // { access_token, token_type }
}

// ---------- TODOS ----------

// GET / -> todos del usuario logueado
export async function getTodos(token) {
  const res = await fetch(`${API_URL}/`, {
    headers: {
      ...authHeaders(token),
    },
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(
      `Error al obtener todos (${res.status}): ${errorText || "Desconocido"}`
    );
  }

  return res.json(); // array de todos
}

// POST /todo
export async function createTodo(token, todo) {
  const res = await fetch(`${API_URL}/todo`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(token),
    },
    body: JSON.stringify(todo),
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(
      `Error al crear todo (${res.status}): ${errorText || "Desconocido"}`
    );
  }

  // el endpoint no devuelve el todo creado, así que simplemente devolvemos ok
  return res.json().catch(() => ({}));
}

// PUT /todo/{id}
export async function updateTodo(token, todo) {
  const { id, title, description, priority, complete } = todo;

  const res = await fetch(`${API_URL}/todo/${id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      ...authHeaders(token),
    },
    body: JSON.stringify({ title, description, priority, complete }),
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(
      `Error al actualizar todo (${res.status}): ${errorText || "Desconocido"}`
    );
  }

  return res.json().catch(() => ({}));
}

// DELETE /todo/{id}
export async function deleteTodo(token, id) {
  const res = await fetch(`${API_URL}/todo/${id}`, {
    method: "DELETE",
    headers: {
      ...authHeaders(token),
    },
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(
      `Error al borrar todo (${res.status}): ${errorText || "Desconocido"}`
    );
  }

  return true;
}
