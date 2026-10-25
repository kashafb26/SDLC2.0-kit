import { useEffect, useState } from "react";
import { api } from "../api";

export default function Board() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api("/api/requests").then(setRows); }, []);
  return (
    <table>
      <thead><tr><th>ID</th><th>Category</th><th>Priority</th><th>Status</th><th>SLA due</th></tr></thead>
      <tbody>{rows.map((r) => <tr key={r.id}><td>{r.id}</td><td>{r.category}</td><td>{r.priority}</td><td>{r.status}</td><td>{r.sla_due_at}</td></tr>)}</tbody>
    </table>
  );
}
