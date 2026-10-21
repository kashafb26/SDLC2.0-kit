From: Dave Okoro (IT, Acme Logistics)
To: (agency)
Date: 2026-10-21
Subject: Re: dispatch system for the driver app

Hi — Priya asked me to describe our dispatch system for you.

It's "DispatchPro 7", installed on a Windows server in our depot, from about 2011. The vendor still sells support but no one here has the manuals any more. It has a SOAP web service (I've seen the ?wsdl page once, didn't save it) on the internal network only, port 8080 I think. Our old handheld scanners used it to:
- download the day's route for a driver (I think it's an operation called GetDriverManifest or something similar, you pass the driver number and date)
- send back delivery status for each stop (delivered / failed + reason code)

Auth is a username/password — the scanners all used the same service account. Not sure if it's basic auth or inside the SOAP header.

Photos aren't supported by DispatchPro at all, we'd need to store those somewhere else.

We're not allowed to open it to the internet without a security review. I can get you VPN access for testing, maybe.

Dave
