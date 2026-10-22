-- PostgreSQL 16 (production RDS engine version 16.3)
CREATE TABLE venue (id uuid PRIMARY KEY, name text NOT NULL, time_zone text NOT NULL DEFAULT 'Europe/London');
CREATE TABLE space (id uuid PRIMARY KEY, venue_id uuid NOT NULL REFERENCES venue(id), name text NOT NULL, capacity int NOT NULL CHECK (capacity > 0), day_rate_pence int NOT NULL CHECK (day_rate_pence >= 0));
CREATE TABLE organiser (id uuid PRIMARY KEY, name text NOT NULL, email text NOT NULL UNIQUE);
CREATE TYPE booking_state AS ENUM ('Enquiry','Provisional','Confirmed','InProgress','Completed','Cancelled','Expired','NoShow');
CREATE TABLE booking (id uuid PRIMARY KEY, space_id uuid NOT NULL REFERENCES space(id), organiser_id uuid NOT NULL REFERENCES organiser(id), first_date date NOT NULL, last_date date NOT NULL, attendees int NOT NULL CHECK (attendees > 0), state booking_state NOT NULL, total_value_pence int NOT NULL);
