// Small Node helper used by the staff CLI to mint a session token.
import jwt from "jsonwebtoken";

const JWT_SECRET = process.env.JWT_SECRET || "dev-secret";

export function staffToken(staffId: string) {
  return jwt.sign({ sub: staffId, role: "staff" }, JWT_SECRET, { expiresIn: "12h" });
}
