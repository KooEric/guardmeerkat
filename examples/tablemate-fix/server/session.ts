// Small Node helper used by the staff CLI to mint a session token.
import jwt from "jsonwebtoken";

const JWT_SECRET = process.env.JWT_SECRET;
if (!JWT_SECRET) throw new Error("JWT_SECRET is not set");

export function staffToken(staffId: string) {
  return jwt.sign({ sub: staffId, role: "staff" }, JWT_SECRET, { expiresIn: "12h" });
}
