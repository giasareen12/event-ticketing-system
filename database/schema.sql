DROP TABLE IF EXISTS EventPromoters CASCADE;
DROP TABLE IF EXISTS Tickets CASCADE;
DROP TABLE IF EXISTS Events CASCADE;
DROP TABLE IF EXISTS TicketTypes CASCADE;
DROP TABLE IF EXISTS Customers CASCADE;
DROP TABLE IF EXISTS Promoters CASCADE;
DROP TABLE IF EXISTS Venues CASCADE;
DROP TABLE IF EXISTS Categories CASCADE;

CREATE TABLE Categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE Venues (
    venue_id SERIAL PRIMARY KEY,
    venue_name VARCHAR(200) NOT NULL,
    address VARCHAR(300),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(10),
    total_capacity INT NOT NULL CHECK (total_capacity > 0),
    venue_type VARCHAR(50)
);

CREATE TABLE Promoters (
    promoter_id SERIAL PRIMARY KEY,
    company_name VARCHAR(200) NOT NULL,
    contact_name VARCHAR(200),
    email VARCHAR(200),
    phone VARCHAR(20)
);

CREATE TABLE Customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    phone VARCHAR(20),
    registration_date DATE DEFAULT CURRENT_DATE
);

CREATE TABLE TicketTypes (
    ticket_type_id SERIAL PRIMARY KEY,
    type_name VARCHAR(50) NOT NULL UNIQUE,
    price_multiplier DECIMAL(3,2) NOT NULL DEFAULT 1.00
);

CREATE TABLE Events (
    event_id SERIAL PRIMARY KEY,
    event_name VARCHAR(200) NOT NULL,
    description TEXT,
    event_date DATE NOT NULL,
    event_time TIME NOT NULL,
    duration_minutes INT,
    venue_id INT NOT NULL REFERENCES Venues(venue_id) ON DELETE RESTRICT,
    category_id INT NOT NULL REFERENCES Categories(category_id) ON DELETE RESTRICT,
    total_capacity INT NOT NULL CHECK (total_capacity > 0),
    tickets_sold INT DEFAULT 0 CHECK (tickets_sold >= 0),
    base_price DECIMAL(10,2) NOT NULL CHECK (base_price >= 0),
    status VARCHAR(20) DEFAULT 'upcoming' CHECK (status IN ('upcoming', 'ongoing', 'completed', 'cancelled'))
);

CREATE TABLE Tickets (
    ticket_id SERIAL PRIMARY KEY,
    event_id INT NOT NULL REFERENCES Events(event_id) ON DELETE CASCADE,
    customer_id INT NOT NULL REFERENCES Customers(customer_id) ON DELETE RESTRICT,
    ticket_type_id INT NOT NULL REFERENCES TicketTypes(ticket_type_id) ON DELETE RESTRICT,
    purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    price DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    seat_section VARCHAR(50),
    seat_number VARCHAR(20),
    status VARCHAR(20) DEFAULT 'confirmed' CHECK (status IN ('confirmed', 'cancelled', 'refunded'))
);

CREATE TABLE EventPromoters (
    event_id INT REFERENCES Events(event_id) ON DELETE CASCADE,
    promoter_id INT REFERENCES Promoters(promoter_id) ON DELETE CASCADE,
    PRIMARY KEY (event_id, promoter_id)
);


CREATE INDEX idx_events_date ON Events(event_date);
CREATE INDEX idx_events_venue ON Events(venue_id);
CREATE INDEX idx_events_category ON Events(category_id);
CREATE INDEX idx_events_status ON Events(status);
CREATE INDEX idx_events_date_status ON Events(event_date, status);
CREATE INDEX idx_tickets_event ON Tickets(event_id);
CREATE INDEX idx_tickets_customer ON Tickets(customer_id);
CREATE INDEX idx_customers_email ON Customers(email);
CREATE INDEX idx_venues_name ON Venues(venue_name);
CREATE INDEX idx_categories_name ON Categories(category_name);
CREATE INDEX idx_events_comprehensive ON Events(event_date, venue_id, category_id, status);

-- display success message
SELECT 'Database schema with indexes created successfully!' AS message;

-- show all indexes created
SELECT
    schemaname,
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;