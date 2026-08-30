"use client";

import { use, useEffect, useState } from "react";
import { getOrder, wsUrl } from "@/lib/api";
import { getSessionToken } from "@/lib/session";
import type { Order, OrderStatus } from "@/lib/types";

const STEPS: OrderStatus[] = [
  "pending",
  "confirmed",
  "preparing",
  "ready",
  "served",
];

export default function OrderStatusPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const [order, setOrder] = useState<Order | null>(null);

  useEffect(() => {
    getOrder(id).then(setOrder).catch(() => {});

    const token = getSessionToken();
    if (!token) return;

    const ws = new WebSocket(wsUrl(token));
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === "order_status_changed" && data.order_id === id) {
        setOrder((prev) => (prev ? { ...prev, status: data.status } : prev));
      }
    };
    return () => ws.close();
  }, [id]);

  if (!order) {
    return (
      <main className="mx-auto max-w-2xl px-4 pt-8 text-center text-neutral-500">
        Loading order…
      </main>
    );
  }

  const currentStep = STEPS.indexOf(order.status);

  return (
    <main className="mx-auto max-w-2xl px-4 pt-8">
      <h1 className="text-2xl font-semibold">Order status</h1>
      <p className="mt-1 text-sm text-neutral-500">Updates live, no need to refresh.</p>

      <ol className="mt-8 space-y-4">
        {STEPS.map((step, i) => (
          <li key={step} className="flex items-center gap-3">
            <span
              className={`h-3 w-3 rounded-full ${
                i <= currentStep ? "bg-neutral-900" : "bg-neutral-200"
              }`}
            />
            <span
              className={i <= currentStep ? "font-medium" : "text-neutral-400"}
            >
              {step[0].toUpperCase() + step.slice(1)}
            </span>
          </li>
        ))}
      </ol>

      {order.status === "cancelled" && (
        <p className="mt-6 text-red-600">This order was cancelled.</p>
      )}
    </main>
  );
}
