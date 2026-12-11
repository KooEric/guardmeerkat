// Returns a short-lived download link for an invoice PDF.
import { admin } from "../_shared/admin.ts";

Deno.serve(async (req) => {
  const { data: { user } } = await admin.auth.getUser(req.headers.get("Authorization")!.replace("Bearer ", ""));
  if (!user) return new Response("sign in first", { status: 401 });

  const { invoiceId } = await req.json();
  const { data: invoice } = await admin.from("invoices").select("pdf_path")
    .eq("id", invoiceId).eq("user_id", user.id).maybeSingle();
  if (!invoice) return new Response("not found", { status: 404 });
  const { data } = await admin.storage.from("customer-documents").createSignedUrl(invoice.pdf_path, 60);
  return new Response(JSON.stringify({ url: data?.signedUrl }));
});
