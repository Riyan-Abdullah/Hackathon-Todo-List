"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import { ApiError, tasksApi } from "@/lib/api";
import type {
  Priority,
  SortOrder,
  StatusFilter,
  Task,
  TaskStats,
  User,
} from "@/lib/types";

interface TaskWorkspaceProps {
  token: string;
  user: User;
  darkMode: boolean;
  onToggleTheme: () => void;
  onSignOut: () => void;
}

interface ToastItem {
  id: number;
  message: string;
  kind: "success" | "error";
  undoTask?: Task;
}

const PRIORITY_WEIGHT: Record<Priority, number> = { high: 3, medium: 2, low: 1 };

function todayIso(): string {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

export function TaskWorkspace({
  token,
  user,
  darkMode,
  onToggleTheme,
  onSignOut,
}: TaskWorkspaceProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [stats, setStats] = useState<TaskStats>({
    total: 0,
    completed: 0,
    incomplete: 0,
    overdue: 0,
  });
  const [storageBackend, setStorageBackend] = useState("sqlite");
  const [loading, setLoading] = useState(true);

  // Add form state
  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState<Priority>("medium");
  const [dueDate, setDueDate] = useState("");
  const [category, setCategory] = useState("");
  const [description, setDescription] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  // Filter & sort state
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [priorityFilter, setPriorityFilter] = useState<"all" | Priority>("all");
  const [sortBy, setSortBy] = useState<SortOrder>("newest");
  const [search, setSearch] = useState("");

  // Edit modal state
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editPriority, setEditPriority] = useState<Priority>("medium");
  const [editDueDate, setEditDueDate] = useState("");
  const [editCategory, setEditCategory] = useState("");
  const [editDescription, setEditDescription] = useState("");
  const [editError, setEditError] = useState<string | null>(null);
  const [savingEdit, setSavingEdit] = useState(false);

  // Delete modal state
  const [deletingTask, setDeletingTask] = useState<Task | null>(null);
  const [deleting, setDeleting] = useState(false);

  // Toasts
  const [toasts, setToasts] = useState<ToastItem[]>([]);

  const pushToast = useCallback(
    (message: string, kind: "success" | "error" = "success", undoTask?: Task) => {
      const id = Date.now() + Math.floor(Math.random() * 1000);
      setToasts((prev) => [...prev, { id, message, kind, undoTask }]);
      setTimeout(() => {
        setToasts((prev) => prev.filter((item) => item.id !== id));
      }, undoTask ? 5000 : 3000);
    },
    []
  );

  const handleApiError = useCallback(
    (err: unknown, fallback: string): string => {
      if (err instanceof ApiError) {
        if (err.status === 401) {
          onSignOut();
        }
        return err.message;
      }
      return fallback;
    },
    [onSignOut]
  );

  const fetchTasks = useCallback(async () => {
    try {
      const data = await tasksApi.list(token);
      setTasks(data.tasks);
      setStats(data.stats);
      setStorageBackend(data.storage);
    } catch (err) {
      pushToast(handleApiError(err, "Failed to load tasks"), "error");
    } finally {
      setLoading(false);
    }
  }, [token, pushToast, handleApiError]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  async function handleCreateTask(e: React.FormEvent) {
    e.preventDefault();
    setFormError(null);
    setSubmitting(true);
    try {
      const created = await tasksApi.create(token, {
        title,
        description,
        priority,
        due_date: dueDate,
        category,
      });
      setTitle("");
      setDescription("");
      setDueDate("");
      setCategory("");
      setPriority("medium");
      await fetchTasks();
      pushToast(`Task #${created.id} added!`);
    } catch (err) {
      setFormError(handleApiError(err, "Failed to create task"));
    } finally {
      setSubmitting(false);
    }
  }

  async function handleToggleComplete(task: Task) {
    try {
      if (task.completed) {
        await tasksApi.incomplete(token, task.id);
        pushToast(`Task #${task.id} marked incomplete`);
      } else {
        await tasksApi.complete(token, task.id);
        pushToast(`Task #${task.id} marked complete`);
      }
      await fetchTasks();
    } catch (err) {
      pushToast(handleApiError(err, "Failed to update task"), "error");
    }
  }

  function openEditModal(task: Task) {
    setEditingTask(task);
    setEditTitle(task.title);
    setEditPriority(task.priority);
    setEditDueDate(task.due_date || "");
    setEditCategory(task.category || "");
    setEditDescription(task.description || "");
    setEditError(null);
  }

  async function handleSaveEdit(e: React.FormEvent) {
    e.preventDefault();
    if (!editingTask) return;
    setEditError(null);
    setSavingEdit(true);
    try {
      await tasksApi.update(token, editingTask.id, {
        title: editTitle,
        description: editDescription,
        priority: editPriority,
        due_date: editDueDate,
        category: editCategory,
      });
      const updatedId = editingTask.id;
      setEditingTask(null);
      await fetchTasks();
      pushToast(`Task #${updatedId} updated!`);
    } catch (err) {
      setEditError(handleApiError(err, "Failed to update task"));
    } finally {
      setSavingEdit(false);
    }
  }

  async function handleConfirmDelete() {
    if (!deletingTask) return;
    const snapshot = deletingTask;
    setDeleting(true);
    try {
      await tasksApi.remove(token, snapshot.id);
      setDeletingTask(null);
      await fetchTasks();
      pushToast(`Task #${snapshot.id} deleted.`, "success", snapshot);
    } catch (err) {
      setDeletingTask(null);
      pushToast(handleApiError(err, "Failed to delete task"), "error");
    } finally {
      setDeleting(false);
    }
  }

  async function handleUndoDelete(toastId: number, snapshot: Task) {
    setToasts((prev) => prev.filter((item) => item.id !== toastId));
    try {
      const recreated = await tasksApi.create(token, {
        title: snapshot.title,
        description: snapshot.description,
        priority: snapshot.priority,
        due_date: snapshot.due_date,
        category: snapshot.category,
      });
      if (snapshot.completed) {
        await tasksApi.complete(token, recreated.id);
      }
      await fetchTasks();
      pushToast(`Restored "${snapshot.title}" as #${recreated.id}`);
    } catch (err) {
      pushToast(handleApiError(err, "Failed to restore task"), "error");
    }
  }

  async function handleMarkAllComplete() {
    try {
      const res = await tasksApi.markAllComplete(token);
      await fetchTasks();
      pushToast(`Marked ${res.updated} task(s) complete.`);
    } catch (err) {
      pushToast(handleApiError(err, "Bulk update failed"), "error");
    }
  }

  async function handleClearCompleted() {
    try {
      const res = await tasksApi.clearCompleted(token);
      await fetchTasks();
      pushToast(`Cleared ${res.cleared} completed task(s).`);
    } catch (err) {
      pushToast(handleApiError(err, "Clear completed failed"), "error");
    }
  }

  const filteredTasks = useMemo(() => {
    const query = search.trim().toLowerCase();
    const list = tasks.filter((task) => {
      if (statusFilter === "active" && task.completed) return false;
      if (statusFilter === "completed" && !task.completed) return false;
      if (priorityFilter !== "all" && task.priority !== priorityFilter) return false;

      if (!query) return true;
      return (
        `#${task.id}`.includes(query) ||
        String(task.id) === query ||
        task.title.toLowerCase().includes(query) ||
        task.description.toLowerCase().includes(query) ||
        task.category.toLowerCase().includes(query)
      );
    });

    list.sort((a, b) => {
      if (sortBy === "newest") return b.id - a.id;
      if (sortBy === "priority") {
        const diff = PRIORITY_WEIGHT[b.priority] - PRIORITY_WEIGHT[a.priority];
        return diff !== 0 ? diff : b.id - a.id;
      }
      if (sortBy === "due") {
        if (a.due_date && b.due_date) {
          return a.due_date.localeCompare(b.due_date) || a.id - b.id;
        }
        if (a.due_date) return -1;
        if (b.due_date) return 1;
        return a.id - b.id;
      }
      return a.id - b.id;
    });

    return list;
  }, [tasks, statusFilter, priorityFilter, sortBy, search]);

  const completionPct =
    stats.total === 0 ? 0 : Math.round((stats.completed / stats.total) * 100);
  const today = todayIso();

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-7">
        {/* Header */}
        <header className="flex flex-wrap items-center justify-between gap-4 mb-6">
          <div className="flex items-center gap-3.5">
            <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 text-white grid place-items-center shadow-lg shadow-indigo-500/25 font-bold text-lg">
              ✓
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight">Todo List Manager</h1>
              <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400">
                Phase II Workspace &bull; Signed in as{" "}
                <span className="font-semibold text-slate-700 dark:text-slate-200">
                  {user.full_name}
                </span>{" "}
                ({user.email})
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <span className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-medium text-slate-600 dark:text-slate-300">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              {storageBackend === "postgresql" ? "Neon / PostgreSQL" : "SQLModel SQLite"}
            </span>
            <button
              type="button"
              onClick={onToggleTheme}
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 transition"
            >
              {darkMode ? "Light Mode" : "Dark Mode"}
            </button>
            <button
              type="button"
              onClick={onSignOut}
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-xs font-semibold text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/50 transition"
            >
              Sign Out
            </button>
          </div>
        </header>

        {/* Stats */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-3.5 mb-6">
          <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Total Tasks
            </span>
            <p className="text-2xl font-bold mt-1">{stats.total}</p>
          </div>
          <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Pending
            </span>
            <div className="flex items-baseline gap-2.5 mt-1">
              <p className="text-2xl font-bold text-amber-600 dark:text-amber-400">
                {stats.incomplete}
              </p>
              {stats.overdue > 0 && (
                <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-red-100 dark:bg-red-950 text-red-600 dark:text-red-400">
                  {stats.overdue} overdue
                </span>
              )}
            </div>
          </div>
          <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Completed
            </span>
            <p className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">
              {stats.completed}
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 shadow-sm flex flex-col justify-center gap-2.5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
                Completion
              </span>
              <span className="text-sm font-bold text-indigo-600 dark:text-indigo-400">
                {completionPct}%
              </span>
            </div>
            <div className="w-full h-2.5 rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
              <div
                className="h-full rounded-full bg-gradient-to-r from-indigo-600 to-emerald-500 transition-all duration-300"
                style={{ width: `${completionPct}%` }}
              />
            </div>
          </div>
        </section>

        {/* Main Workspace */}
        <main className="grid grid-cols-1 lg:grid-cols-[350px_minmax(0,1fr)] gap-5 items-start">
          {/* Add Form */}
          <aside className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-md">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold">Add New Task</h2>
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 border border-slate-200 dark:border-slate-700">
                Owner Scoped
              </span>
            </div>

            <form onSubmit={handleCreateTask} className="space-y-3.5" noValidate>
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-sm font-semibold" htmlFor="add-title">
                    Title <span className="text-red-500">*</span>
                  </label>
                  <span className="text-xs text-slate-400">{title.length} / 100</span>
                </div>
                <input
                  id="add-title"
                  type="text"
                  maxLength={100}
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Deploy Phase II API"
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-2.5">
                <div>
                  <label className="block text-sm font-semibold mb-1" htmlFor="add-priority">
                    Priority
                  </label>
                  <select
                    id="add-priority"
                    value={priority}
                    onChange={(e) => setPriority(e.target.value as Priority)}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  >
                    <option value="high">High</option>
                    <option value="medium">Medium</option>
                    <option value="low">Low</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-semibold mb-1" htmlFor="add-due">
                    Due Date
                  </label>
                  <input
                    id="add-due"
                    type="date"
                    value={dueDate}
                    onChange={(e) => setDueDate(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-sm font-semibold" htmlFor="add-category">
                    Category / Tag
                  </label>
                  <span className="text-xs text-slate-400">Max 30</span>
                </div>
                <input
                  id="add-category"
                  type="text"
                  maxLength={30}
                  list="phase2-categories"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  placeholder="e.g., Work, Personal, Study"
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
                <datalist id="phase2-categories">
                  <option value="Work" />
                  <option value="Personal" />
                  <option value="Study" />
                  <option value="Shopping" />
                </datalist>
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-sm font-semibold" htmlFor="add-desc">
                    Description
                  </label>
                  <span className="text-xs text-slate-400">{description.length} / 500</span>
                </div>
                <textarea
                  id="add-desc"
                  rows={3}
                  maxLength={500}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Optional details..."
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>

              {formError && (
                <div
                  role="alert"
                  className="rounded-xl border border-red-300 dark:border-red-800 bg-red-50 dark:bg-red-950/60 px-3 py-2 text-xs font-medium text-red-700 dark:text-red-300"
                >
                  {formError}
                </div>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-semibold py-2.5 text-sm transition"
              >
                {submitting ? "Adding..." : "+ Add Task"}
              </button>
            </form>
          </aside>

          {/* Task List */}
          <section className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 shadow-md">
            <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
              <h2 className="text-lg font-bold">My Tasks</h2>
              <div className="inline-flex bg-slate-100 dark:bg-slate-800 p-1 rounded-xl gap-1">
                {(["all", "active", "completed"] as StatusFilter[]).map((tab) => {
                  const count =
                    tab === "all"
                      ? stats.total
                      : tab === "active"
                      ? stats.incomplete
                      : stats.completed;
                  return (
                    <button
                      key={tab}
                      type="button"
                      onClick={() => setStatusFilter(tab)}
                      className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize transition flex items-center gap-1.5 ${
                        statusFilter === tab
                          ? "bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm"
                          : "text-slate-500 dark:text-slate-400"
                      }`}
                    >
                      {tab}
                      <span className="px-1.5 py-0.5 rounded-full text-[11px] bg-indigo-500/15 text-indigo-600 dark:text-indigo-400">
                        {count}
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-[minmax(0,1fr)_145px_165px] gap-2.5 mb-3">
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search title, description, tag, or #ID..."
                className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value as "all" | Priority)}
                className="rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
              >
                <option value="all">All Priorities</option>
                <option value="high">High Priority</option>
                <option value="medium">Medium Priority</option>
                <option value="low">Low Priority</option>
              </select>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as SortOrder)}
                className="rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
              >
                <option value="newest">Newest First</option>
                <option value="priority">Priority (High-Low)</option>
                <option value="due">Due Date (Earliest)</option>
                <option value="id">ID (Oldest)</option>
              </select>
            </div>

            <div className="flex flex-wrap items-center gap-2 mb-4">
              <button
                type="button"
                disabled={stats.incomplete === 0}
                onClick={handleMarkAllComplete}
                className="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700 disabled:opacity-50"
              >
                Mark All Done
              </button>
              <button
                type="button"
                disabled={stats.completed === 0}
                onClick={handleClearCompleted}
                className="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-xs font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-700 disabled:opacity-50"
              >
                Clear Completed
              </button>
            </div>

            {loading ? (
              <div className="py-12 text-center text-sm text-slate-500">Loading your tasks...</div>
            ) : filteredTasks.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/40 py-12 px-4 text-center">
                <p className="font-semibold text-base mb-1">
                  {tasks.length === 0 ? "No tasks yet" : "No matching tasks"}
                </p>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                  {tasks.length === 0
                    ? "Create your first task using the form on the left."
                    : "Try adjusting your search or filter controls."}
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {filteredTasks.map((task) => {
                  const isOverdue = Boolean(
                    !task.completed && task.due_date && task.due_date < today
                  );
                  const isDueToday = Boolean(
                    !task.completed && task.due_date && task.due_date === today
                  );
                  return (
                    <article
                      key={task.id}
                      className={`grid grid-cols-[auto_minmax(0,1fr)_auto] items-start gap-3.5 p-4 rounded-xl border transition ${
                        task.completed
                          ? "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 opacity-80"
                          : isOverdue
                          ? "bg-slate-50 dark:bg-slate-800/60 border-red-300 dark:border-red-800"
                          : "bg-slate-50 dark:bg-slate-800/60 border-slate-200 dark:border-slate-800"
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => handleToggleComplete(task)}
                        aria-label={
                          task.completed
                            ? `Mark task #${task.id} incomplete`
                            : `Mark task #${task.id} complete`
                        }
                        className={`mt-0.5 w-6 h-6 rounded-md border-2 grid place-items-center text-xs font-bold transition ${
                          task.completed
                            ? "bg-emerald-500 border-emerald-500 text-white"
                            : "bg-white dark:bg-slate-900 border-slate-300 dark:border-slate-600 hover:border-indigo-500"
                        }`}
                      >
                        {task.completed ? "✓" : ""}
                      </button>

                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-1.5 mb-1.5">
                          <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-slate-500">
                            #{task.id}
                          </span>
                          <span
                            className={`text-[11px] font-bold uppercase px-2 py-0.5 rounded-full ${
                              task.completed
                                ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400"
                                : "bg-amber-500/15 text-amber-600 dark:text-amber-400"
                            }`}
                          >
                            {task.completed ? "Completed" : "Pending"}
                          </span>
                          <span
                            className={`text-[11px] font-bold uppercase px-2 py-0.5 rounded-full ${
                              task.priority === "high"
                                ? "bg-red-500/15 text-red-600 dark:text-red-400"
                                : task.priority === "medium"
                                ? "bg-blue-500/15 text-blue-600 dark:text-blue-400"
                                : "bg-slate-200 dark:bg-slate-700 text-slate-600 dark:text-slate-300"
                            }`}
                          >
                            {task.priority}
                          </span>
                          {task.category && (
                            <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-indigo-500/15 text-indigo-600 dark:text-indigo-400">
                              {task.category}
                            </span>
                          )}
                          {task.due_date && (
                            <span
                              className={`text-[11px] font-semibold px-2 py-0.5 rounded-full ${
                                isOverdue
                                  ? "bg-red-500/15 text-red-600 dark:text-red-400"
                                  : isDueToday
                                  ? "bg-amber-500/15 text-amber-600 dark:text-amber-400"
                                  : "bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-slate-500"
                              }`}
                            >
                              {isOverdue
                                ? `Overdue: ${task.due_date}`
                                : isDueToday
                                ? `Due Today (${task.due_date})`
                                : `Due ${task.due_date}`}
                            </span>
                          )}
                        </div>
                        <h3
                          className={`font-semibold text-base break-words ${
                            task.completed ? "line-through text-slate-400" : ""
                          }`}
                        >
                          {task.title}
                        </h3>
                        {task.description && (
                          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1 whitespace-pre-wrap break-words">
                            {task.description}
                          </p>
                        )}
                      </div>

                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={() => openEditModal(task)}
                          className="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800 transition"
                        >
                          Edit
                        </button>
                        <button
                          type="button"
                          onClick={() => setDeletingTask(task)}
                          className="px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-semibold hover:border-red-300 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/60 dark:hover:text-red-400 transition"
                        >
                          Delete
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </section>
        </main>
      </div>

      {/* Edit Modal */}
      {editingTask && (
        <div
          className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm grid place-items-center p-4"
          role="dialog"
          aria-modal="true"
        >
          <div className="w-full max-w-lg rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-2xl">
            <div className="flex items-start justify-between mb-4">
              <div>
                <h2 className="text-lg font-bold">Edit Task</h2>
                <p className="text-xs text-slate-500">Task #{editingTask.id}</p>
              </div>
              <button
                type="button"
                onClick={() => setEditingTask(null)}
                className="px-2.5 py-1 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-semibold"
              >
                Close
              </button>
            </div>

            <form onSubmit={handleSaveEdit} className="space-y-3.5" noValidate>
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-sm font-semibold">Title</label>
                  <span className="text-xs text-slate-400">{editTitle.length} / 100</span>
                </div>
                <input
                  type="text"
                  maxLength={100}
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>

              <div className="grid grid-cols-2 gap-2.5">
                <div>
                  <label className="block text-sm font-semibold mb-1">Priority</label>
                  <select
                    value={editPriority}
                    onChange={(e) => setEditPriority(e.target.value as Priority)}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                  >
                    <option value="high">High</option>
                    <option value="medium">Medium</option>
                    <option value="low">Low</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-semibold mb-1">Due Date</label>
                  <input
                    type="date"
                    value={editDueDate}
                    onChange={(e) => setEditDueDate(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-semibold mb-1">Category</label>
                <input
                  type="text"
                  maxLength={30}
                  value={editCategory}
                  onChange={(e) => setEditCategory(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>

              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-sm font-semibold">Description</label>
                  <span className="text-xs text-slate-400">{editDescription.length} / 500</span>
                </div>
                <textarea
                  rows={3}
                  maxLength={500}
                  value={editDescription}
                  onChange={(e) => setEditDescription(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-sm"
                />
              </div>

              {editError && (
                <div className="rounded-xl border border-red-300 bg-red-50 dark:bg-red-950/60 px-3 py-2 text-xs font-medium text-red-700 dark:text-red-300">
                  {editError}
                </div>
              )}

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEditingTask(null)}
                  className="px-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-sm font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingEdit}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold disabled:opacity-60"
                >
                  {savingEdit ? "Saving..." : "Save Changes"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Modal */}
      {deletingTask && (
        <div
          className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm grid place-items-center p-4"
          role="dialog"
          aria-modal="true"
        >
          <div className="w-full max-w-sm rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-6 shadow-2xl">
            <h2 className="text-lg font-bold mb-2">Delete Task?</h2>
            <p className="text-sm text-slate-500 dark:text-slate-400 mb-5">
              Delete task #{deletingTask.id} (&ldquo;{deletingTask.title}&rdquo;)?
            </p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setDeletingTask(null)}
                className="px-4 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-sm font-semibold"
              >
                Cancel
              </button>
              <button
                type="button"
                disabled={deleting}
                onClick={handleConfirmDelete}
                className="px-4 py-2 rounded-xl bg-red-600 hover:bg-red-700 text-white text-sm font-semibold disabled:opacity-60"
              >
                {deleting ? "Deleting..." : "Delete Task"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Toasts */}
      <div className="fixed right-5 bottom-5 z-50 flex flex-col gap-2 max-w-sm">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={`px-4 py-3 rounded-xl shadow-lg text-sm font-medium flex items-center justify-between gap-3 border-l-4 bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-900 ${
              t.kind === "error" ? "border-red-500" : "border-emerald-500"
            }`}
          >
            <span>{t.message}</span>
            {t.undoTask && (
              <button
                type="button"
                onClick={() => handleUndoDelete(t.id, t.undoTask!)}
                className="px-2.5 py-1 rounded-md bg-white/15 dark:bg-slate-900/15 text-xs font-bold hover:bg-white/25"
              >
                Undo
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
