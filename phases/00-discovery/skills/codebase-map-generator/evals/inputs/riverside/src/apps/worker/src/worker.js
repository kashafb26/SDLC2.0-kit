const { Worker } = require("bullmq");
const { Pool } = require("pg");
const sgMail = require("@sendgrid/mail");
const { templates } = require("./templates");

sgMail.setApiKey(process.env.SENDGRID_API_KEY);
const db = new Pool({ connectionString: process.env.DATABASE_URL });

new Worker("notifications", async (job) => {
  const { rows } = await db.query(
    `SELECT r.*, t.email AS tenant_email, c.email AS contractor_email, p.address
       FROM maintenance_requests r
       JOIN tenants t ON t.id = r.tenant_id
       JOIN properties p ON p.id = r.property_id
       LEFT JOIN contractors c ON c.id = r.contractor_id
      WHERE r.id = $1`, [job.data.requestId]);
  const r = rows[0];
  if (!r) return;
  const msgs = templates(job.name, r, job.data);
  for (const m of msgs) await sgMail.send({ from: "repairs@riverside-lettings.example", ...m });
}, { connection: { url: process.env.REDIS_URL }, concurrency: 5 });

// Escalate requests past their SLA every 15 minutes
setInterval(async () => {
  const { rows } = await db.query("SELECT id FROM maintenance_requests WHERE sla_due_at < now() AND status NOT IN ('completed','closed','rejected')");
  for (const r of rows) await sgMail.send({ to: "lettings-team@riverside-lettings.example", from: "repairs@riverside-lettings.example", subject: `SLA breached: request ${r.id}`, text: `Request ${r.id} is past its SLA.` });
}, 15 * 60 * 1000);
