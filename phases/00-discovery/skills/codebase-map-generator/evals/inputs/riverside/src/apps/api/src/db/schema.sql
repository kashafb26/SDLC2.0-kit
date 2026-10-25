CREATE TABLE properties (
  id SERIAL PRIMARY KEY,
  address TEXT NOT NULL,
  landlord_ref TEXT NOT NULL
);

CREATE TABLE tenants (
  id SERIAL PRIMARY KEY,
  property_id INT REFERENCES properties(id),
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  phone TEXT
);

CREATE TABLE contractors (
  id SERIAL PRIMARY KEY,
  company TEXT NOT NULL,
  trade TEXT NOT NULL CHECK (trade IN ('plumbing','electrical','gas','general','locksmith')),
  email TEXT NOT NULL
);

CREATE TYPE request_status AS ENUM ('reported','triaged','assigned','scheduled','completed','closed','rejected');
CREATE TYPE request_priority AS ENUM ('emergency','urgent','routine');

CREATE TABLE maintenance_requests (
  id SERIAL PRIMARY KEY,
  property_id INT REFERENCES properties(id),
  tenant_id INT REFERENCES tenants(id),
  contractor_id INT REFERENCES contractors(id),
  category TEXT NOT NULL,
  description TEXT NOT NULL,
  priority request_priority NOT NULL DEFAULT 'routine',
  status request_status NOT NULL DEFAULT 'reported',
  sla_due_at TIMESTAMPTZ,
  photo_keys TEXT[] DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT now()
);
