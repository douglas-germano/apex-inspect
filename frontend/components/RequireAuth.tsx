"use client";

import { useEffect } from "react";
import { getToken } from "@/lib/api";
import { useClientReady } from "@/lib/browser";

export function RequireAuth({ children }: { children: React.ReactNode }) {
  const clientReady = useClientReady();
  const hasToken = clientReady && Boolean(getToken());

  useEffect(() => {
    if (clientReady && !hasToken) {
      window.location.href = "/login";
    }
  }, [clientReady, hasToken]);

  if (!clientReady || !hasToken) return null;
  return <>{children}</>;
}
