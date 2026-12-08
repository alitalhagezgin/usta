"use client";

import { useEffect } from "react";
import { useTaskStore } from "@/store/useTaskStore";
import { NewTaskForm } from "./NewTaskForm";
import { TaskItem } from "./TaskItem";

export function TaskList() {
  const { tasks, loading, error, fetchTasks } = useTaskStore();

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  if (loading) return <p>Loading tasks…</p>;
  if (error) return <p className="text-red-600">{error}</p>;

  return (
    <section className="flex flex-col gap-4">
      <NewTaskForm />
      {tasks.length === 0 ? (
        <p className="text-gray-500">No tasks yet.</p>
      ) : (
        <ul className="flex flex-col divide-y">
          {tasks.map((task) => (
            <TaskItem key={task.id} task={task} />
          ))}
        </ul>
      )}
    </section>
  );
}
