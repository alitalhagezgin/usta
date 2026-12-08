"use client";

import { useState } from "react";
import { useTaskStore } from "@/store/useTaskStore";

export function NewTaskForm() {
  const addTask = useTaskStore((s) => s.addTask);
  const [title, setTitle] = useState("");

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!title.trim()) return;
    await addTask(title);
    setTitle("");
  }

  return (
    <form onSubmit={handleSubmit} className="flex gap-2">
      <input
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="What needs doing?"
        className="flex-1 rounded border px-3 py-2"
      />
      <button type="submit" className="rounded bg-black px-4 py-2 text-white">
        Add
      </button>
    </form>
  );
}
