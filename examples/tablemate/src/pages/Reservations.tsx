import { useEffect, useState } from "react";
import { supabase } from "../lib/supabase";

type Reservation = { id: string; guest_name: string; phone: string; party_size: number; starts_at: string; status: string };

export default function Reservations() {
  const [rows, setRows] = useState<Reservation[]>([]);

  useEffect(() => {
    supabase.from("reservations").select("*").order("starts_at").then(({ data }) => setRows(data ?? []));
  }, []);

  async function cancel(id: string) {
    await supabase.from("reservations").update({ status: "cancelled" }).eq("id", id);
    setRows((r) => r.map((x) => (x.id === id ? { ...x, status: "cancelled" } : x)));
  }

  return (
    <ul>
      {rows.map((r) => (
        <li key={r.id}>
          {r.guest_name} · {r.party_size} · {new Date(r.starts_at).toLocaleString()} · {r.status}
          <button onClick={() => cancel(r.id)}>Cancel</button>
        </li>
      ))}
    </ul>
  );
}
