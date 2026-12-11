import { useEffect, useState } from "react";
import { supabase } from "../lib/supabase";

export default function Account() {
  const [profile, setProfile] = useState<any>(null);
  const [invoices, setInvoices] = useState<any[]>([]);
  const [payments, setPayments] = useState<any[]>([]);

  useEffect(() => {
    (async () => {
      const { data: { user } } = await supabase.auth.getUser();
      if (!user) return;
      setProfile((await supabase.from("profiles").select("*").eq("id", user.id).single()).data);
      setInvoices((await supabase.from("invoices").select("*").eq("user_id", user.id)).data ?? []);
      setPayments((await supabase.from("payments").select("*")).data ?? []);
    })();
  }, []);

  async function openInvoice(id: string) {
    const { data } = await supabase.functions.invoke("get-invoice", { body: { invoiceId: id } });
    window.open(data.url, "_blank");
  }

  return (
    <div>
      <h2>{profile?.full_name}</h2>
      {invoices.map((i) => <button key={i.id} onClick={() => openInvoice(i.id)}>Invoice {i.number}</button>)}
      <p>{payments.length} payments</p>
    </div>
  );
}
