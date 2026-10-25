function templates(event, r, data) {
  if (event === "request-reported") {
    return [{ to: r.tenant_email, subject: "We've received your repair request", text: `Request ${r.id} for ${r.address} is logged (${r.priority}).` }];
  }
  if (event === "status-changed" && data.to === "assigned" && r.contractor_email) {
    return [
      { to: r.contractor_email, subject: `New job: ${r.category} at ${r.address}`, text: r.description },
      { to: r.tenant_email, subject: "A contractor has been assigned", text: `Request ${r.id} is assigned.` },
    ];
  }
  if (event === "status-changed") {
    return [{ to: r.tenant_email, subject: `Your request is now ${data.to}`, text: `Request ${r.id}: ${data.to}.` }];
  }
  return [];
}
module.exports = { templates };
