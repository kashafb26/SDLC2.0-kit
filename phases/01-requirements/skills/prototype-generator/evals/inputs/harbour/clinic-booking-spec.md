# Harbour Physio: Online Booking, Reminders and Diary View: Requirements Specification v0.2

## 1. Overview
Harbour Physio wants patients to book appointments online, receive reminders, and let front-desk staff see the day's diary. Three capabilities, one system.

## 2. Domain
- **Patient**: a person registered with the clinic. Has a name, mobile number and email.
- **Clinician**: a physiotherapist. Works set days. A Clinician has many Slots.
- **Slot**: a bookable 30-minute period of one Clinician. A Slot is `Open`, `Held`, `Booked` or `Blocked`.
- **Appointment**: a Patient's booking of one Slot. States: `Requested` → `Confirmed` → `Attended` | `Missed`; also `Cancelled`.
- **Reminder**: a message sent to a Patient about an Appointment. States: `Scheduled` → `Sent` | `Failed`.

### Rules
1. A Slot can hold at most one Appointment.
2. A Patient may hold at most 3 `Requested` or `Confirmed` Appointments at a time.
3. A Slot is `Held` for 10 minutes while a Patient completes a booking; if not confirmed it returns to `Open`.
4. A Patient can cancel up to 24 hours before the Appointment; later cancellations need the front desk, and the Appointment is marked `Missed` if the Patient does not attend.
5. A Reminder is sent 24 hours and 2 hours before a `Confirmed` Appointment; none is sent for a `Cancelled` one.
6. If a Reminder fails twice, the front desk is alerted and the Reminder is `Failed`.
7. Front-desk staff may book, move or cancel any Appointment for a Patient who has phoned in.
8. Only a Clinician may mark an Appointment `Attended`.

## 3. Capability A: Online booking (patients)
- A1. A Patient browses Open Slots by Clinician and date and books one.
- A2. The system shows a confirmation and sends a confirmation email.
- A3. A Patient views and cancels their own Appointments.
- AC: a Patient who already holds 3 Appointments is told why they cannot book another.

## 4. Capability B: Reminders
- B1. Reminders are sent by SMS and email according to rule 5.
- B2. A Patient can opt out of SMS and still receive email.
- AC: a `Cancelled` Appointment never triggers a Reminder.

## 5. Capability C: Front-desk diary
- C1. Front desk sees each Clinician's day as a grid of Slots with Patient names.
- C2. Front desk books, moves and cancels on a Patient's behalf (rule 7).
- C3. Front desk sees failed Reminders (rule 6).
- AC: moving an Appointment frees the old Slot and holds the new one.

## 6. Non-functional
- Pages load in under 2 seconds on a typical mobile connection.
- Patient data is kept in the UK and is accessible only to authorised staff.
- The diary must be usable by staff with no training beyond 15 minutes.

## 7. Technical notes from the engineering team
- Backend: Node.js 20 with Express; PostgreSQL 16 with tables `appointments`, `slots`, `reminders`.
- REST API: `POST /api/appointments`, `DELETE /api/appointments/:id`, `GET /api/slots?clinician=&date=`.
- SMS via the Twilio Programmable Messaging API; the auth token is read from the env var `TWILIO_AUTH_TOKEN`.
- A cron job runs every 5 minutes to queue due Reminders and to release expired holds.
- Frontend: React 18 with Vite, deployed to an S3 bucket behind CloudFront.
- Must run on the clinic's existing AWS account (a stated business constraint from the Practice Manager).

## 8. Out of scope
- Online payment. Insurance claims. A patient mobile app.
