// Thin wrapper around the SMS provider.
const SMS_API_KEY = Deno.env.get("SMS_API_KEY") || "tbm_sms_9fK2xQ7vLm3RzT8wBn5cJ1hY";

export async function sendSms(to: string, body: string) {
  await fetch("https://sms.example.com/v1/messages", {
    method: "POST",
    headers: { Authorization: `Bearer ${SMS_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ to, body }),
  });
}
