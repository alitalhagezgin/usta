import { create } from "zustand";
import type { Task } from "@/types/task";

type TaskState = {
  tasks: Task[];
  loading: boolean;
  error: string | null;
  fetchTasks: () => Promise<void>;
  addTask: (title: string) => Promise<void>;
  toggleTask: (id: string) => Promise<void>;
  removeTask: (id: string) => Promise<void>;
};

export const useTaskStore = create<TaskState>((set, get) => ({
  tasks: [],
  loading: false,
  error: null,

  fetchTasks: async () => {
    set({ loading: true, error: null });
    const res = await fetch("/api/tasks");
    if (!res.ok) {
      set({ loading: false, error: "Could not load tasks" });
      return;
    }
    set({ tasks: await res.json(), loading: false });
  },

  addTask: async (title) => {
    const res = await fetch("/api/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title }),
    });
    if (res.ok) {
      const task: Task = await res.json();
      set({ tasks: [task, ...get().tasks] });
    }
  },

  toggleTask: async (id) => {
    const task = get().tasks.find((t) => t.id === id);
    if (!task) return;
    // Optimistic update: flip first, then tell the server.
    set({ tasks: get().tasks.map((t) => (t.id === id ? { ...t, done: !t.done } : t)) });
    await fetch(`/api/tasks/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ done: !task.done }),
    });
  },

  removeTask: async (id) => {
    set({ tasks: get().tasks.filter((t) => t.id !== id) });
    await fetch(`/api/tasks/${id}`, { method: "DELETE" });
  },
}));
