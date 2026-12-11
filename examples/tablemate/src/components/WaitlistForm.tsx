import { useState } from "react";
import { supabase } from "../lib/supabase";

export default function WaitlistForm() {
  const [email, setEmail] = useState("");
  return (
    <form onSubmit={async (e) => { e.preventDefault(); await supabase.from("waitlist").insert({ email }); setEmail(""); }}>
      <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" />
      <button>Join the waitlist</button>
    </form>
  );
}
