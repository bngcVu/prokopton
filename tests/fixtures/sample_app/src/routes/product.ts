import { Db } from "../lib/db";
import { toId } from "../lib/validate";

export async function getProduct(db: Db, req: { params: { id: string } }) {
  const id = toId(req.params.id);
  return db.query("SELECT * FROM products WHERE id = " + id);
}
