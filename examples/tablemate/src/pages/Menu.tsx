import { useEffect, useState } from "react";
import { supabase } from "../lib/supabase";

export default function Menu() {
  const [items, setItems] = useState<{ id: string; name: string; price_cents: number }[]>([]);
  useEffect(() => {
    supabase.from("menu_items").select("id,name,price_cents").then(({ data }) => setItems(data ?? []));
  }, []);
  return <ul>{items.map((i) => <li key={i.id}>{i.name} · {(i.price_cents / 100).toFixed(2)}</li>)}</ul>;
}
