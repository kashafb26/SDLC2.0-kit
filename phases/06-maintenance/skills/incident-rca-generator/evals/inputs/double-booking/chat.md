# Support thread — EventSpace (times as shown in Slack, UK)
[Mon 09:14] Venue Manager (Riverside Hall): Two organisers both have Confirmed Bookings for the Main Hall on Sat 14 Nov. Both paid deposits. How?!
[Mon 09:40] Support: escalating to eng
[Mon 10:05] Eng (on-call): looking. booking-svc logs only kept 24h so can't see when they were created
[Mon 10:22] Eng (on-call): probably Leo's migration last week dropped the unique index on held_dates, he always rushes migrations
[Mon 10:30] Eng lead: let's not guess — can someone check the schema in prod?
[Mon 11:02] Support: venue manager wants to know which organiser keeps the date
