export type Priority = "low" | "medium" | "high";
export type StatusFilter = "all" | "active" | "completed";
export type SortOrder = "newest" | "priority" | "due" | "id";

export interface User {
  id: number;
  email: string;
  full_name: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Task {
  id: number;
  owner_id: number;
  title: string;
  description: string;
  completed: boolean;
  priority: Priority;
  due_date: string;
  category: string;
  created_at: string;
  updated_at: string;
}

export interface TaskStats {
  total: number;
  completed: number;
  incomplete: number;
  overdue: number;
}

export interface TaskListResponse {
  tasks: Task[];
  stats: TaskStats;
  storage: string;
}

export interface TaskCreateInput {
  title: string;
  description: string;
  priority: Priority;
  due_date: string;
  category: string;
}

export interface TaskUpdateInput {
  title?: string;
  description?: string;
  priority?: Priority;
  due_date?: string;
  category?: string;
}
