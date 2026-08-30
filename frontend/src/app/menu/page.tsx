"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { getMenu } from "@/lib/api";
import { useCart } from "@/lib/cart";
import type { MenuCategory } from "@/lib/types";

export default function MenuPage() {
  const [categories, setCategories] = useState<MenuCategory[]>([]);
  const [error, setError] = useState<string | null>(null);
  const { lines, addItem, total } = useCart();

  useEffect(() => {
    getMenu()
      .then(setCategories)
      .catch(() => setError("Couldn't load the menu. Pull to refresh."));
  }, []);

  const itemCount = lines.reduce((sum, l) => sum + l.quantity, 0);

  return (
    <main className="mx-auto max-w-2xl px-4 pb-28 pt-8">
      <h1 className="text-2xl font-semibold">Menu</h1>
      {error && <p className="mt-4 text-red-600">{error}</p>}

      {categories.map((category) => (
        <section key={category.id} className="mt-8">
          <h2 className="text-lg font-medium text-neutral-700">{category.name}</h2>
          <div className="mt-3 divide-y divide-neutral-200">
            {category.items.map((item) => (
              <div key={item.id} className="flex items-start justify-between gap-4 py-4">
                <div>
                  <p className="font-medium">{item.name}</p>
                  {item.description && (
                    <p className="text-sm text-neutral-500">{item.description}</p>
                  )}
                  {item.allergens.length > 0 && (
                    <p className="mt-1 text-xs text-neutral-400">
                      Allergens: {item.allergens.join(", ")}
                    </p>
                  )}
                  <p className="mt-1 text-sm font-medium">${item.price}</p>
                </div>
                <button
                  onClick={() => addItem(item)}
                  disabled={!item.is_available}
                  className="shrink-0 rounded-full border border-neutral-300 px-4 py-1.5 text-sm font-medium disabled:opacity-40"
                >
                  {item.is_available ? "Add" : "Sold out"}
                </button>
              </div>
            ))}
          </div>
        </section>
      ))}

      {itemCount > 0 && (
        <Link
          href="/cart"
          className="fixed inset-x-4 bottom-6 flex items-center justify-between rounded-full bg-neutral-900 px-6 py-3.5 text-white shadow-lg"
        >
          <span>{itemCount} item{itemCount > 1 ? "s" : ""}</span>
          <span className="font-medium">View cart · ${total.toFixed(2)}</span>
        </Link>
      )}
    </main>
  );
}
