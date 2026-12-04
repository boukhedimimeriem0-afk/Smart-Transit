
-- Smart Transit & QR Ticketing System
-- PostgreSQL database initialization

-- 1. Bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id BIGSERIAL PRIMARY KEY,
    passenger_name VARCHAR(150) NOT NULL,
    origin VARCHAR(150) NOT NULL,
    destination VARCHAR(150) NOT NULL,
    travel_date DATE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 2. Tickets table
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id BIGINT NOT NULL REFERENCES bookings(id),
    status VARCHAR(10) NOT NULL DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'USED')),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 3. Validations table
CREATE TABLE IF NOT EXISTS validations (
    id BIGSERIAL PRIMARY KEY,
    ticket_id UUID NOT NULL UNIQUE
        REFERENCES tickets(ticket_id),
    validated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    result VARCHAR(30) NOT NULL
);

-- 4. Indexes
CREATE INDEX IF NOT EXISTS idx_tickets_booking_id
ON tickets(booking_id);

CREATE INDEX IF NOT EXISTS idx_validations_validated_at
ON validations(validated_at);
