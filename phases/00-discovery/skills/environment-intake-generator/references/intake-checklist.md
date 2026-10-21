# Environment Intake Checklist

Topics to cover. Skip what the inputs already answer, and ask only what's missing. Each answer needs a source and an owner.

## 1. Systems
- Which systems are involved (own, third-party, legacy)? Purpose, business owner, technical owner.
- Technology, version, hosting (on-premises, cloud, SaaS), region.
- How other systems talk to it (API, file drop, database link, manual export).
- Data it holds; criticality; known fragility or change freezes.
- Support status (vendor support, end of life).

## 2. Data
- Where does the data that matters live? Who owns it? How fresh, how large?
- Sensitivity (personal, financial, health, confidential) and classification scheme.
- Can data leave the customer's environment? To where? Any approvals?
- Test or masked data available? Production data allowed in lower environments?

## 3. Identity and access
- How do staff and contractors authenticate (SSO, MFA, directory)?
- How would we get: accounts, roles, API credentials, VPN, jump host, VDI, repository access?
- Who approves each, and how long does it take? Is a background check, training or NDA required first?
- Service accounts: who issues them, rotation rules, where secrets are held?

## 4. Network and security
- Firewall, proxy, allow-list rules; inbound and outbound restrictions.
- Required security reviews, pen tests, questionnaires or sign-offs before go-live.
- Encryption, logging and audit requirements; data residency.
- Third-party tools allowed (SaaS, AI tools, package registries) from their network?

## 5. Environments
- Which exist: development, test, staging, production? Who controls each?
- How are they refreshed, and how often? Parity with production?
- Can we deploy ourselves, or does the customer's team do it? Through which pipeline?
- Change windows, freeze periods, change-board process, lead time for a change.

## 6. Tooling
- Source control, CI/CD, ticketing, monitoring and alerting, documentation, chat.
- Who needs access to which, and should we use theirs or ours?

## 7. Compliance and policy
- Applicable regulations or standards (e.g. GDPR, HIPAA, PCI, SOC 2, ISO 27001) and internal policies.
- Retention, audit and breach-notification obligations.

## 8. People
- Who decides, who approves, who can unblock access, who supports the systems?
- Working hours, time zones, escalation path, on-call.

## 9. Timing
- Any fixed dates, freezes, seasonal peaks, audits or other projects touching the same systems.
