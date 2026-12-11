import { supabase } from "./supabase";

export async function suggestReply(note: string): Promise<string> {
  const { data } = await supabase.functions.invoke("suggest-reply", { body: { note } });
  return data?.reply ?? "";
}
