"use client";

import React, { useEffect, useState } from "react";
import { AuthPanel } from "@/components/AuthPanel";
import { TaskWorkspace } from "@/components/TaskWorkspace";
import { authApi, getStoredToken, setStoredToken } from "@/lib/api";
import type { User } from "@/lib/types";

export default function HomePage() {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [checkingSession, setCheckingSession] = useState(true);
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    try {
      const savedTheme = window.localStorage.getItem("todo_phase2_theme");
      const isDark = savedTheme === "dark";
      setDarkMode(isDark);
      document.documentElement.classList.toggle("dark", isDark);
    } catch {
      // Ignore storage errors
    }

    const stored = getStoredToken();
    if (!stored) {
      setCheckingSession(false);
      return;
    }

    authApi
      .me(stored)
      .then((profile) => {
        setToken(stored);
        setUser(profile);
      })
      .catch(() => {
        setStoredToken(null);
      })
      .finally(() => {
        setCheckingSession(false);
      });
  }, []);

  function handleToggleTheme() {
    const next = !darkMode;
    setDarkMode(next);
    document.documentElement.classList.toggle("dark", next);
    try {
      window.localStorage.setItem("todo_phase2_theme", next ? "dark" : "light");
    } catch {
      // Ignore storage errors
    }
  }

  function handleAuthenticated(newToken: string, profile: User) {
    setStoredToken(newToken);
    setToken(newToken);
    setUser(profile);
  }

  function handleSignOut() {
    setStoredToken(null);
    setToken(null);
    setUser(null);
  }

  if (checkingSession) {
    return (
      <div className="min-h-screen grid place-items-center bg-slate-50 dark:bg-slate-950 text-sm text-slate-500">
        Checking session...
      </div>
    );
  }

  if (!token || !user) {
    return (
      <AuthPanel
        onAuthenticated={handleAuthenticated}
        darkMode={darkMode}
        onToggleTheme={handleToggleTheme}
      />
    );
  }

  return (
    <TaskWorkspace
      token={token}
      user={user}
      darkMode={darkMode}
      onToggleTheme={handleToggleTheme}
      onSignOut={handleSignOut}
    />
  );
}
