import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { db } from "@/lib/db";
import { getSessionUserId } from "@/lib/session";

type Props = { params: Promise<{ id: string }> };

export default async function TaskDetailPage({ params }: Props) {
  const userId = await getSessionUserId();
  if (!userId) {
    redirect("/login");
  }

  const { id } = await params;
  const task = await db.task.findFirst({ where: { id, ownerId: userId } });
  if (!task) {
    notFound();
  }

  return (
    <article className="flex flex-col gap-4">
      <Link href="/tasks" className="text-sm text-gray-500">
        ← Back to tasks
      </Link>
      <h1 className="text-2xl font-semibold">{task.title}</h1>
      <p>Status: {task.done ? "Done" : "Open"}</p>
      {task.dueDate && <p>Due: {task.dueDate.toLocaleDateString()}</p>}
      {task.notes && <p className="whitespace-pre-wrap">{task.notes}</p>}
    </article>
  );
}
