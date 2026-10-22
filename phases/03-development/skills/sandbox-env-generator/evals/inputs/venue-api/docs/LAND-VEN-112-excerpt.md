# LAND-VEN-112 v1.0 (Approved) — excerpt: Limits and Rules

| ID | Area | Rule | Owner | Source |
|---|---|---|---|---|
| LIM-01 | Residency | All customer and demo data stays in the EU (AWS eu-west-1 or eu-west-2) | Customer DPO | SRC-02 security policy §3 |
| LIM-02 | Accounts | Demo and test environments are built only in the agency's own sandbox AWS account, never in the customer's production account (prod account is managed by customer IT) | Customer IT | SRC-03 email |
| LIM-03 | Tagging | Every cloud resource carries `owner` and `cost-centre` tags; the agency's cost centre for this engagement is `CC-4471` | Agency finance | SRC-05 |
| LIM-04 | Data | No production booking or customer data outside the production account | Customer DPO | SRC-02 §5 |
