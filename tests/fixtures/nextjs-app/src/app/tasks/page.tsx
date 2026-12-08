import { redirect } from "next/navigation";
import { getSessionUserId } from "@/lib/session";
import { TaskList } from "@/components/TaskList";

export default async function TasksPage() {
  const userId = await getSessionUserId();
  if (!userId) {
    redirect("/login");
  }

  return (
    <section className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold">My tasks</h1>
      <TaskList />
    </section>
  );
}
