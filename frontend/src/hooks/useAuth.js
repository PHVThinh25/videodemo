import React, { useEffect, useState, useContext, createContext } from "react";
import { loginApi, meApi } from "../services/auth";
import { api, setAuthToken } from "../services/client";

const AuthCtx = createContext(null);

export function AuthProvider({ children }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token) {
      setAuthToken(token);
    }
    meApi()
      .then((u) => {
        setUser(u);
        setIsAuthenticated(true);
      })
      .catch(() => {})
      .finally(() => setIsLoading(false));
  }, []);

  const login = async (email, password) => {
    try {
      const { access_token } = await loginApi(email, password);
      setAuthToken(access_token);
      const u = await meApi();
      setUser(u);
      setIsAuthenticated(true);
      return true;
    } catch (e) {
      return false;
    }
  };
  const logout = () => {
    setAuthToken(null);
    setUser(null);
    setIsAuthenticated(false);
  };

  return (
    <AuthCtx.Provider
      value={{ isAuthenticated, isLoading, user, login, logout }}
    >
      {children}
    </AuthCtx.Provider>
  );
}

export function useAuth() {
  return (
    useContext(AuthCtx) || {
      isAuthenticated: false,
      isLoading: false,
      user: null,
      login: async () => false,
      logout: () => {},
    }
  );
}
