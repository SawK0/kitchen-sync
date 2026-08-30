export default function Home() {
  return (
    <main className="mx-auto flex max-w-md flex-1 flex-col items-center justify-center px-6 text-center">
      <h1 className="text-2xl font-semibold">KitchenSync</h1>
      <p className="mt-3 text-neutral-500">
        Scan the QR code on your table to view the menu and place an order.
        Order status updates live, no app install needed.
      </p>
    </main>
  );
}
