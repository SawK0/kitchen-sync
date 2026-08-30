import type { MenuCategory, Order } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!res.ok) {
    throw new Error(`${init?.method ?? "GET"} ${path} failed: ${res.status}`);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

export function createSession(qrToken: string) {
  return api<{ session_token: string }>("/sessions", {
    method: "POST",
    body: JSON.stringify({ qr_token: qrToken }),
  });
}

export function getMenu() {
  return api<MenuCategory[]>("/menu");
}

export function createOrder(
  sessionToken: string,
  items: { menu_item_id: string; quantity: number; notes?: string }[],
) {
  return api<Order>("/orders", {
    method: "POST",
    headers: { "X-Session-Token": sessionToken },
    body: JSON.stringify({ items }),
  });
}

export function getOrder(orderId: string) {
  return api<Order>(`/orders/${orderId}`);
}

export function wsUrl(sessionToken: string) {
  const wsBase = API_URL.replace(/^http/, "ws");
  return `${wsBase}/ws/table/${sessionToken}`;
}
