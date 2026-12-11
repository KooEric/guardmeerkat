// Deletes waitlist entries older than a day. Called by the scheduler with a shared secret.
import { admin } from "../_shared/admin.ts";

Deno.serve(async (req) => {
  if (req.headers.get("x-cron-secret") !== Deno.env.get("CRON_SECRET")) {
    return new Response("forbidden", { status: 403 });
  }
  const cutoff = new Date(Date.now() - 86_400_000).toISOString();
  await admin.from("waitlist").delete().lt("created_at", cutoff);
  return new Response("ok");
});
