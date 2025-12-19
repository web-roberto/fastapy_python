// src/App.jsx
import React, { useState } from "react";
import { useAuth } from "./AuthContext";
import LoginForm from "./components/LoginForm";
import RegisterForm from "./components/RegisterForm";
import TodoPage from "./components/TodoPage";

export default function App() {
  const { isAuthenticated } = useAuth();
  const [tab, setTab] = useState("login");

  if (isAuthenticated) {
    return <TodoPage />;
  }

  return (
    <div className="auth-layout">
      <div className="tabs">
        <button
          className={tab === "login" ? "tab active" : "tab"}
          onClick={() => setTab("login")}
        >
          Iniciar sesión
        </button>
        <button
          className={tab === "register" ? "tab active" : "tab"}
          onClick={() => setTab("register")}
        >
          Registro
        </button>
      </div>

      {tab === "login" ? <LoginForm /> : <RegisterForm />}
    </div>
  );
}
