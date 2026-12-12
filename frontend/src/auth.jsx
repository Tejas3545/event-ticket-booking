import { createContext, useContext, useEffect, useState } from "react";
import { AUTH_EXPIRED_EVENT, api, tokenStore } from "./api";

const USER_KEY = "event-tickets.user";
const AuthContext = createContext(null);

function readStoredUser() {
  const raw = localStorage.getItem(USER_KEY);
  return raw && tokenStore.get() ? JSON.parse(raw) : null;
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(readStoredUser);

  function saveSession(data) {
    tokenStore.set(data.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(data.user));
    setUser(data.user);
  }

  function logout() {
    tokenStore.clear();
    localStorage.removeItem(USER_KEY);
    setUser(null);
  }

  // Any 401 on a token-bearing request means the session is over.
  useEffect(() => {
    window.addEventListener(AUTH_EXPIRED_EVENT, logout);
    return () => window.removeEventListener(AUTH_EXPIRED_EVENT, logout);
  }, []);

  const login = async (email, password) =>
    saveSession(await api("/api/auth/login", { method: "POST", body: { email, password }, auth: false }));

  const register = async (name, email, password) =>
    saveSession(
      await api("/api/auth/register", { method: "POST", body: { name, email, password }, auth: false })
    );

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>{children}</AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
