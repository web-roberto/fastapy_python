// src/AuthContext.jsx
import React, { createContext, useContext, useEffect, useState } from "react";
import { loginUser, registerUser } from "./api";

const AuthContext = createContext(null);

export function useAuth() {
  return useContext(AuthContext);
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(null);
  const [username, setUsername] = useState(null);
  const [loading, setLoading] = useState(true);

  // Cargar estado desde localStorage
  useEffect(() => {
    const saved = localStorage.getItem("auth");
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        setToken(parsed.token);
        setUsername(parsed.username);
      } catch {
        // ignorar
      }
    }
    setLoading(false);
  }, []);

  const handleLogin = async ({ username, password }) => {
    const data = await loginUser({ username, password });
    setToken(data.access_token);
    setUsername(username);
    localStorage.setItem(
      "auth",
      JSON.stringify({ token: data.access_token, username })
    );
  };

  const handleRegister = async (userData) => {
    await registerUser(userData);
    // después de registrar, podrías loguear automáticamente, pero aquí lo dejamos manual
  };

  const logout = () => {
    setToken(null);
    setUsername(null);
    localStorage.removeItem("auth");
  };

  const value = {
    token,
    username,
    loading,
    login: handleLogin,
    register: handleRegister,
    logout,
    isAuthenticated: !!token,
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
}
