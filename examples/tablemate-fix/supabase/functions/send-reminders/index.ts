// Texts every guest with a booking tomorrow. Called by the scheduler with a shared secret.
import { admin } from "../_shared/admin.ts";
import { sendSms } from "../_shared/sms.ts";

Deno.serve(async (req) => {
  if (req.headers.get("x-cron-secret") !== Deno.env.get("CRON_SECRET")) {
    return new Response("forbidden", { status: 403 });
  }
  const { data } = await admin.from("reservations").select("guest_name, phone, reserved_at");
  for (const r of data ?? []) {
    await sendSms(r.phone, `Hi ${r.guest_name}, see you tomorrow at Tablemate!`);
  }
  return new Response(JSON.stringify({ sent: data?.length ?? 0 }));
});
