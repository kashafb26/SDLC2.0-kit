import { useState } from "react";
import { api } from "../api";

export default function ReportRepair() {
  const [sent, setSent] = useState(null);
  async function submit(e) {
    e.preventDefault();
    const form = new FormData(e.target);
    setSent(await api("/api/requests", { method: "POST", body: form }));
  }
  if (sent) return <p>Thanks — request {sent.id} is logged.</p>;
  return (
    <form onSubmit={submit}>
      <select name="category"><option>Plumbing</option><option>Heating</option><option>Electrics</option><option>Other</option></select>
      <select name="priority"><option value="routine">Routine</option><option value="urgent">Urgent</option><option value="emergency">Emergency</option></select>
      <textarea name="description" required />
      <input type="file" name="photos" multiple accept="image/*" />
      <button>Report repair</button>
    </form>
  );
}
