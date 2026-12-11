import OpenAI from "openai";

// Suggests a friendly reply to a guest's special request.
const client = new OpenAI({
  apiKey: import.meta.env.VITE_OPENAI_API_KEY,
  dangerouslyAllowBrowser: true,
});

export async function suggestReply(request: string) {
  const res = await client.chat.completions.create({
    model: "gpt-5-mini",
    messages: [
      { role: "system", content: "You write short, warm replies for a restaurant host." },
      { role: "user", content: request },
    ],
  });
  return res.choices[0]?.message?.content ?? "";
}
