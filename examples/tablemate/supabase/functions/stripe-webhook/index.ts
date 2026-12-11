// Marks an invoice as paid when Stripe says the checkout finished.
import { admin } from "../_shared/admin.ts";

Deno.serve(async (req) => {
  const event = await req.json();
  if (event.type === "checkout.session.completed") {
    const invoiceId = event.data.object.metadata.invoice_id;
    await admin.from("invoices").update({ status: "paid" }).eq("id", invoiceId);
  }
  return new Response("ok");
});
