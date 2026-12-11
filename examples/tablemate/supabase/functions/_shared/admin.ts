// Server-only client. Edge functions run on Supabase, so the service role key never reaches a browser.
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

export const admin = createClient(
  Deno.env.get("SUPABASE_URL")!,
  Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,
);
