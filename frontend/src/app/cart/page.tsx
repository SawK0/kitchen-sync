"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createOrder } from "@/lib/api";
import { getSessionToken } from "@/lib/session";
import { useCart } from "@/lib/cart";

export default function CartPage() {
  const { lines, addItem, removeItem, clear, total } = useCart();
  const router = useRouter();
  const [placing, setPlacing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function placeOrder() {
    const token = getSessionToken();
    if (!token) {
      setError("Your session expired, please rescan the table QR code.");
      return;
    }
    setPlacing(true);
    setError(null);
    try {
      const order = await createOrder(
        token,
        lines.map((l) => ({ menu_item_id: l.menuItemId, quantity: l.quantity })),
      );
      clear();
      router.push(`/orders/${order.id}`);
    } catch {
      setError("Couldn't place the order, please try again.");
    } finally {
      setPlacing(false);
    }
  }

  if (lines.length === 0) {
    return (
      <main className="mx-auto max-w-2xl px-4 pt-8 text-center text-neutral-500">
        Your cart is empty.
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-2xl px-4 pb-28 pt-8">
      <h1 className="text-2xl font-semibold">Your order</h1>
      <div className="mt-6 divide-y divide-neutral-200">
        {lines.map((line) => (
          <div key={line.menuItemId} className="flex items-center justify-between py-4">
            <div>
              <p className="font-medium">{line.name}</p>
              <p className="text-sm text-neutral-500">
                ${line.price} × {line.quantity}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={() => removeItem(line.menuItemId)}
                className="h-8 w-8 rounded-full border border-neutral-300"
              >
                −
              </button>
              <span>{line.quantity}</span>
              <button
                onClick={() => addItem({ id: line.menuItemId, name: line.name, price: line.price, description: null, image_url: null, ingredients: [], allergens: [], is_available: true })}
                className="h-8 w-8 rounded-full border border-neutral-300"
              >
                +
              </button>
            </div>
          </div>
        ))}
      </div>

      {error && <p className="mt-4 text-red-600">{error}</p>}

      <button
        onClick={placeOrder}
        disabled={placing}
        className="fixed inset-x-4 bottom-6 rounded-full bg-neutral-900 px-6 py-3.5 text-white shadow-lg disabled:opacity-60"
      >
        {placing ? "Placing order…" : `Place order · $${total.toFixed(2)}`}
      </button>
    </main>
  );
}
