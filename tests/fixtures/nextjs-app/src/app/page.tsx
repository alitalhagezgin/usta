import Link from "next/link";

export default function HomePage() {
  return (
    <section className="flex flex-col gap-4">
      <h1 className="text-3xl font-bold">Get things done, one task at a time.</h1>
      <p className="text-gray-600">
        Taskly keeps your to-dos in one place. Sign in to see your board.
      </p>
      <Link href="/tasks" className="w-fit rounded bg-black px-4 py-2 text-white">
        Open my tasks
      </Link>
    </section>
  );
}
