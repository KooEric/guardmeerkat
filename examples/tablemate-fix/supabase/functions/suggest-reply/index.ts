// The model key stays on the server; the browser calls this function instead.
Deno.serve(async (req) => {
  const { note } = await req.json();
  const res = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: { Authorization: `Bearer ${Deno.env.get("OPENAI_API_KEY")}`, "Content-Type": "application/json" },
    body: JSON.stringify({ model: "gpt-4o-mini", messages: [{ role: "user", content: `Reply politely to this guest note: ${note}` }] }),
  });
  const json = await res.json();
  return new Response(JSON.stringify({ reply: json.choices?.[0]?.message?.content ?? "" }));
});
