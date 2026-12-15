import type {
  AuthResponse,
  Task,
  TaskCreateInput,
  TaskListResponse,
  TaskUpdateInput,
  User,
} from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "") || "http://127.0.0.1:8000";

const TOKEN_STORAGE_KEY = "todo_phase2_token";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      window.localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage errors
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail =
      typeof data.detail === "string"
        ? data.detail
        : Array.isArray(data.detail) && data.detail[0]?.msg
        ? String(data.detail[0].msg)
        : data.error || `Request failed (${res.status})`;
    throw new ApiError(detail, res.status);
  }

  return data as T;
}

export const authApi = {
  register(email: string, full_name: string, password: string): Promise<AuthResponse> {
    return request<AuthResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, full_name, password }),
    });
  },
  login(email: string, password: string): Promise<AuthResponse> {
    return request<AuthResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },
  me(token: string): Promise<User> {
    return request<User>("/api/auth/me", {}, token);
  },
};

export const tasksApi = {
  list(token: string): Promise<TaskListResponse> {
    return request<TaskListResponse>("/api/tasks", {}, token);
  },
  create(token: string, input: TaskCreateInput): Promise<Task> {
    return request<Task>(
      "/api/tasks",
      { method: "POST", body: JSON.stringify(input) },
      token
    );
  },
  update(token: string, taskId: number, input: TaskUpdateInput): Promise<Task> {
    return request<Task>(
      `/api/tasks/${taskId}`,
      { method: "PUT", body: JSON.stringify(input) },
      token
    );
  },
  complete(token: string, taskId: number): Promise<Task> {
    return request<Task>(`/api/tasks/${taskId}/complete`, { method: "PATCH" }, token);
  },
  incomplete(token: string, taskId: number): Promise<Task> {
    return request<Task>(`/api/tasks/${taskId}/incomplete`, { method: "PATCH" }, token);
  },
  remove(token: string, taskId: number): Promise<{ deleted: boolean; id: number }> {
    return request<{ deleted: boolean; id: number }>(
      `/api/tasks/${taskId}`,
      { method: "DELETE" },
      token
    );
  },
  markAllComplete(token: string): Promise<{ updated: number }> {
    return request<{ updated: number }>("/api/tasks/mark-all-complete", { method: "POST" }, token);
  },
  clearCompleted(token: string): Promise<{ cleared: number }> {
    return request<{ cleared: number }>("/api/tasks/clear-completed", { method: "POST" }, token);
  },
};
