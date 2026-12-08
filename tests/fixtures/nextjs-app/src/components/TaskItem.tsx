"use client";

import Link from "next/link";
import type { Task } from "@/types/task";
import { useTaskStore } from "@/store/useTaskStore";

export function TaskItem({ task }: { task: Task }) {
  const toggleTask = useTaskStore((s) => s.toggleTask);
  const removeTask = useTaskStore((s) => s.removeTask);

  return (
    <li className="flex items-center gap-3 py-2">
      <input
        type="checkbox"
        checked={task.done}
        onChange={() => toggleTask(task.id)}
        aria-label={`Mark ${task.title} as done`}
      />
      <Link href={`/tasks/${task.id}`} className={task.done ? "text-gray-400 line-through" : ""}>
        {task.title}
      </Link>
      <button onClick={() => removeTask(task.id)} className="ml-auto text-sm text-red-600">
        Delete
      </button>
    </li>
  );
}
