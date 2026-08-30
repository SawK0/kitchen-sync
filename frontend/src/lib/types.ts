export type MenuItem = {
  id: string;
  name: string;
  description: string | null;
  price: string;
  image_url: string | null;
  ingredients: string[];
  allergens: string[];
  is_available: boolean;
};

export type MenuCategory = {
  id: string;
  name: string;
  sort_order: number;
  items: MenuItem[];
};

export type OrderStatus =
  | "pending"
  | "confirmed"
  | "preparing"
  | "ready"
  | "served"
  | "completed"
  | "cancelled";

export type OrderItemOut = {
  id: string;
  menu_item_id: string;
  quantity: number;
  notes: string | null;
};

export type Order = {
  id: string;
  table_id: string;
  status: OrderStatus;
  created_at: string;
  items: OrderItemOut[];
};

export type CartLine = {
  menuItemId: string;
  name: string;
  price: string;
  quantity: number;
  notes?: string;
};
