// Marks an invoice as paid when Stripe says the checkout finished.
import Stripe from "https://esm.sh/stripe@17";
import { admin } from "../_shared/admin.ts";

const stripe = new Stripe(Deno.env.get("STRIPE_SECRET_KEY")!);

Deno.serve(async (req) => {
  let event;
  try {
    event = await stripe.webhooks.constructEventAsync(
      await req.text(),
      req.headers.get("stripe-signature")!,
      Deno.env.get("STRIPE_WEBHOOK_SECRET")!,
    );
  } catch {
    return new Response("bad signature", { status: 400 });
  }
  if (event.type === "checkout.session.completed") {
    const invoiceId = event.data.object.metadata!.invoice_id;
    await admin.from("invoices").update({ status: "paid" }).eq("id", invoiceId);
  }
  return new Response("ok");
});
