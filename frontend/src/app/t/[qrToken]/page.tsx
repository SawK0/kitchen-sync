"use client";

import { use, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { createSession } from "@/lib/api";
import { setSessionToken } from "@/lib/session";

export default function TableEntry({
  params,
}: {
  params: Promise<{ qrToken: string }>;
}) {
  const { qrToken } = use(params);
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    createSession(qrToken)
      .then(({ session_token }) => {
        setSessionToken(session_token);
        router.replace("/menu");
      })
      .catch(() => setError("This QR code isn't recognized. Ask staff for help."));
  }, [qrToken, router]);

  return (
    <main className="flex min-h-screen items-center justify-center p-6 text-center">
      {error ? (
        <p className="text-red-600">{error}</p>
      ) : (
        <p className="text-neutral-500">Setting up your table…</p>
      )}
    </main>
  );
}
