import { NextResponse, type NextRequest } from "next/server";

// Send signed-out visitors to /login before any task page renders.
export function middleware(request: NextRequest) {
  const session = request.cookies.get("taskly_session");
  if (!session) {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("from", request.nextUrl.pathname);
    return NextResponse.redirect(loginUrl);
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/tasks/:path*"],
};
