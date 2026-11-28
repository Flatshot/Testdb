-- Schema for testdb: a small group of veterinary clinics.
-- Applied by db.init_db(); every statement is safe to re-run.
--
-- The ninth schema in this repo, after a college, a field-service workshop,
-- a railway, a district hospital, a public library, a city bike-hire scheme,
-- a parcel courier and a group of hotels. A vet's diary keeps the shapes the
-- hotels taught -- MONEY in cents, a parent with a trail of child rows, a
-- NULL that is a category, one site that closes part-way through, ranges
-- that must not overlap -- and changes three things. The ranges are now
-- TIMES OF DAY, not dates. The parent has a parent: a payment belongs to an
-- appointment, which belongs to a pet, which belongs to an owner. And one
-- table points at ITSELF: every vet but a partner reports to another vet.
--
--   appointments          one visit: a pet, a vet, starts_at .. ends_at, both
--                         timestamps on the same day. The range is half-open:
--                         a vet is busy at time t when starts_at <= t < ends_at,
--                         and one appointment may begin the minute another
--                         ends. status says what became of it: 'booked' (not
--                         yet due when the data ends), 'attended', 'cancelled'
--                         or 'no_show'. weight_g is the pet's weight if it was
--                         put on the scales, NULL if not
--   treatments            the lines of the bill for an attended appointment:
--                         a kind, a quantity and a price each. A line costs
--                         qty * unit_cents
--   payments              money against an appointment: a deposit when a
--                         surgery is booked, the owner's payment on the day,
--                         an insurer's payment some weeks later, and a
--                         NEGATIVE amount for a refund
--   pets                  an animal, owned by one owner; insurer is NULL for
--                         the many that are not insured, died_on NULL for the
--                         living, microchip NULL for those without one
--   owners                a person; plan is NULL for the many who are not on
--                         a care plan, email NULL for those who gave none
--   vets                  work at one clinic; reports_to is another vet's
--                         vet_id, NULL for the partner at the top of a clinic
--   clinics               the sites
--
-- Carried over on purpose, so familiar questions have a home:
--
--   clinics.closed_on     NULL while open; one clinic closes during the data
--                         and another opens during it
--   vets.left_on          NULL while employed
--   owners.plan           the NULL that is a category, not a gap
--   appointments.cancelled_at
--                         NULL unless the appointment was cancelled, tied to
--                         status by a CHECK
--   species, reason, status, grade, kind, method
--                         categories with a fixed list of values
--
-- Dates are TEXT 'YYYY-MM-DD' and timestamps TEXT 'YYYY-MM-DD HH:MM'. Both
-- compare correctly as text. The data ends at 2026-09-30 23:59.

CREATE TABLE IF NOT EXISTS clinics (
    clinic_id  INTEGER PRIMARY KEY,
    name       TEXT    NOT NULL UNIQUE,
    town       TEXT    NOT NULL,
    opened_on  TEXT    NOT NULL,
    -- NULL while the clinic is open
    closed_on  TEXT
);

CREATE TABLE IF NOT EXISTS vets (
    vet_id     INTEGER PRIMARY KEY,
    clinic_id  INTEGER NOT NULL REFERENCES clinics(clinic_id),
    name       TEXT    NOT NULL,
    grade      TEXT    NOT NULL CHECK (grade IN ('partner', 'senior', 'vet', 'graduate')),
    -- the vet this one answers to; NULL for a partner
    reports_to INTEGER REFERENCES vets(vet_id),
    hired_on   TEXT    NOT NULL,
    -- NULL while employed
    left_on    TEXT
);

CREATE TABLE IF NOT EXISTS owners (
    owner_id      INTEGER PRIMARY KEY,
    name          TEXT    NOT NULL,
    town          TEXT    NOT NULL,
    -- NULL for an owner who never gave one
    email         TEXT,
    -- NULL for an owner who is not on a care plan
    plan          TEXT    CHECK (plan IN ('basic', 'plus')),
    -- the day the group first had this person on its books
    registered_on TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS pets (
    pet_id     INTEGER PRIMARY KEY,
    owner_id   INTEGER NOT NULL REFERENCES owners(owner_id),
    name       TEXT    NOT NULL,
    species    TEXT    NOT NULL CHECK (species IN ('dog', 'cat', 'rabbit', 'bird', 'reptile')),
    sex        TEXT    NOT NULL CHECK (sex IN ('F', 'M')),
    born_on    TEXT    NOT NULL,
    -- NULL while the animal is alive
    died_on    TEXT,
    -- fifteen digits; NULL for an animal with no chip
    microchip  TEXT    UNIQUE,
    -- NULL for an animal that is not insured
    insurer    TEXT    CHECK (insurer IN ('Petsure', 'Tailwind', 'Fourpaws')),
    CHECK (died_on IS NULL OR died_on >= born_on)
);

CREATE TABLE IF NOT EXISTS appointments (
    appt_id      INTEGER PRIMARY KEY,
    pet_id       INTEGER NOT NULL REFERENCES pets(pet_id),
    vet_id       INTEGER NOT NULL REFERENCES vets(vet_id),
    booked_at    TEXT    NOT NULL,
    starts_at    TEXT    NOT NULL,
    -- the minute the vet is free again: minutes = ends_at - starts_at
    ends_at      TEXT    NOT NULL,
    reason       TEXT    NOT NULL CHECK (reason IN ('checkup', 'vaccination', 'illness', 'injury',
                                                    'dental', 'surgery', 'emergency')),
    status       TEXT    NOT NULL CHECK (status IN ('booked', 'attended', 'cancelled', 'no_show')),
    -- NULL unless the appointment was cancelled
    cancelled_at TEXT,
    -- grams on the scales that day; NULL if the pet was not weighed
    weight_g     INTEGER CHECK (weight_g > 0),
    CHECK (ends_at > starts_at),
    CHECK ((status = 'cancelled') = (cancelled_at IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS treatments (
    treatment_id INTEGER PRIMARY KEY,
    appt_id      INTEGER NOT NULL REFERENCES appointments(appt_id),
    kind         TEXT    NOT NULL CHECK (kind IN ('consultation', 'vaccine', 'medication', 'test',
                                                  'xray', 'surgery', 'dental', 'microchip')),
    qty          INTEGER NOT NULL CHECK (qty >= 1),
    -- the price of ONE, in whole cents: a line costs qty * unit_cents
    unit_cents   INTEGER NOT NULL CHECK (unit_cents > 0)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id   INTEGER PRIMARY KEY,
    appt_id      INTEGER NOT NULL REFERENCES appointments(appt_id),
    paid_at      TEXT    NOT NULL,
    -- whole cents; a negative amount is a refund
    amount_cents INTEGER NOT NULL CHECK (amount_cents <> 0),
    method       TEXT    NOT NULL CHECK (method IN ('card', 'cash', 'transfer', 'insurance'))
);

CREATE INDEX IF NOT EXISTS idx_vets_clinic        ON vets(clinic_id);
CREATE INDEX IF NOT EXISTS idx_pets_owner         ON pets(owner_id);
CREATE INDEX IF NOT EXISTS idx_appts_pet          ON appointments(pet_id);
CREATE INDEX IF NOT EXISTS idx_appts_vet          ON appointments(vet_id, starts_at);
CREATE INDEX IF NOT EXISTS idx_appts_starts       ON appointments(starts_at);
CREATE INDEX IF NOT EXISTS idx_treatments_appt    ON treatments(appt_id);
CREATE INDEX IF NOT EXISTS idx_payments_appt      ON payments(appt_id);
CREATE INDEX IF NOT EXISTS idx_clinics_name       ON clinics(name COLLATE NOCASE);
