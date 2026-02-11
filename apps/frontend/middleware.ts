import type { NextRequest } from "next/server";

import { NextResponse } from "next/server";

import { COOKIE_NAME } from "@/lib/config/vars";

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  const PUBLIC_FILE = /\.(.*)$/;
  const publicRoutes = ["/login", "/api/health"]; // Add other public routes if needed

  const isPublicRoute = publicRoutes.some((route) =>
    pathname.startsWith(route),
  );
  const isPublicFile = PUBLIC_FILE.test(pathname);
  const isNextInternal = pathname.startsWith("/_next");

  if (isPublicRoute || isPublicFile || isNextInternal) {
    return NextResponse.next();
  }

  const meCookie = request.cookies.get(COOKIE_NAME);

  if (!meCookie) {
    return logout();
  } else {
    const exp = JSON.parse(atob(meCookie.value.split(".")[1])).exp;
    const now = Math.floor(Date.now() / 1000);

    if (now >= exp) {
      return logout();
    }
  }

  function logout() {
    const loginUrl = request.nextUrl.clone();

    loginUrl.pathname = "/login";

    return NextResponse.redirect(loginUrl);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/:path*"],
};
