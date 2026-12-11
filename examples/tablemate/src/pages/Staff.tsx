import { useEffect, useState } from "react";
import { supabase } from "../lib/supabase";
import { suggestReply } from "../lib/ai";

export default function Staff() {
  const [notes, setNotes] = useState<any[]>([]);
  const [contacts, setContacts] = useState<any[]>([]);
  const [draft, setDraft] = useState("");

  useEffect(() => {
    supabase.from("staff_notes").select("*").then(({ data }) => setNotes(data ?? []));
    supabase.from("customer_contacts").select("*").then(({ data }) => setContacts(data ?? []));
  }, []);

  return (
    <div>
      <h2>Staff</h2>
      {notes.map((n) => <p key={n.id}>{n.body}</p>)}
      <p>{contacts.length} guests on file</p>
      <button onClick={async () => setDraft(await suggestReply("Table by the window, nut allergy"))}>Draft a reply</button>
      <pre>{draft}</pre>
    </div>
  );
}
