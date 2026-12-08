import Link from "next/link";
import { getSessionUserId } from "@/lib/session";

export async function Header() {
  const userId = await getSessionUserId();

  return (
    <header className="flex items-center justify-between border-b px-6 py-4">
      <Link href="/" className="text-lg font-semibold">
        Taskly
      </Link>
      <nav className="flex items-center gap-4 text-sm">
        {userId ? (
          <>
            <Link href="/tasks">My tasks</Link>
            <form action="/api/auth/logout" method="post">
              <button type="submit">Log out</button>
            </form>
          </>
        ) : (
          <Link href="/login">Log in</Link>
        )}
      </nav>
    </header>
  );
}
