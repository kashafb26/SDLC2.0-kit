# VEN-112: Venue Booking Management — Requirement Spec

**Requested by:** Operations (Venue Partnerships team)
**Product:** EventSpace platform

## 1. Background
Organisers currently email Venue Managers to book event spaces, and confirmations, deposits and cancellations are tracked in spreadsheets. Double-bookings happened 9 times last quarter. We need booking management inside the platform.

## 2. Domain
- A **Venue** has one or more **Spaces** (e.g. "Main Hall", "Terrace"). Each Space has a capacity and a day rate.
- An **Organiser** creates a **Booking** for one Space for one or more consecutive dates.
- A **Venue Manager** manages the Bookings for the Venues they are assigned to. A Venue can have several Venue Managers.
- A Booking requires a **Deposit** before it can be confirmed. A Booking produces one **Invoice** when it is Completed.
- When a Space is not available for the requested dates, the Organiser can join the **Waitlist** for that Space and dates, which creates a **Waitlist Entry**.

## 3. Booking lifecycle
A Booking moves through these states:

- **Enquiry**: created by the Organiser; dates are not yet reserved.
- **Provisional**: the Venue Manager accepts the Enquiry; the dates are held for the Organiser.
- **Confirmed**: the Deposit has been paid.
- **In Progress**: the event has started (first booked date reached).
- **Completed**: the last booked date has passed; Invoice is generated.
- **Cancelled**: cancelled by the Organiser or Venue Manager from Enquiry, Provisional or Confirmed.
- **Expired**: a Provisional Booking whose hold lapsed without a Deposit.
- **No-Show**: a Confirmed Booking where the Organiser did not arrive on the first date (marked by the Venue Manager).

## 4. Business rules
1. A Provisional Booking holds the dates for **72 hours**. If the Deposit is not paid within 72 hours the Booking becomes Expired and the dates are released.
2. The Deposit is **25% of the total booking value** (day rate × number of dates).
3. An Organiser may have at most **2 Provisional Bookings for the same Space on the same date**.
4. Cancellation of a Confirmed Booking by the Organiser:
   - more than 30 days before the first date: Deposit refunded minus a £50 admin fee
   - 14–30 days before: 50% of the Deposit refunded
   - less than 14 days before: no refund
5. Cancellation by the Venue Manager always refunds the Deposit in full.
6. When dates are released (Cancelled or Expired), Waitlist Entries for that Space and those dates are offered the dates in **first-come-first-served** order. The offered Organiser has 24 hours to accept, which creates a Provisional Booking for them; otherwise the offer passes to the next Waitlist Entry.
7. A Venue Manager may override rule 3 for a specific Organiser.
8. The number of attendees on a Booking must not exceed the Space capacity.

## 5. Notes
- The Venue Manager sees a calendar of all Bookings per Space (some managers call it the "reservation calendar").
- The ops team sometimes talks about putting a "Hold" on a Space for maintenance; not sure if this is the same as Provisional.
- Out of scope for this phase: integration with Xero for Invoices. Invoices are generated as PDF only.
