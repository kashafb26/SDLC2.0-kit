// Repair SLAs agreed with landlords (hours to attend)
const SLA_HOURS = { emergency: 24, urgent: 72, routine: 336 };

const TRANSITIONS = {
  reported: ["triaged", "rejected"],
  triaged: ["assigned", "rejected"],
  assigned: ["scheduled"],
  scheduled: ["completed"],
  completed: ["closed"],
  closed: [],
  rejected: [],
};

const slaHours = (priority) => SLA_HOURS[priority] ?? SLA_HOURS.routine;
const canTransition = (from, to) => (TRANSITIONS[from] || []).includes(to);

module.exports = { SLA_HOURS, TRANSITIONS, slaHours, canTransition };
