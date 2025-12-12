INSERT INTO Categories (category_name, description) VALUES
('Concert', 'Live music performances'),
('Sports', 'Sporting events and games'),
('Theater', 'Plays, musicals, and theatrical performances'),
('Comedy', 'Stand-up comedy and comedy shows'),
('Festival', 'Music festivals and cultural events');

INSERT INTO Venues (venue_name, address, city, state, zip_code, total_capacity, venue_type) VALUES
('Madison Square Garden', '4 Pennsylvania Plaza', 'New York', 'NY', '10001', 20000, 'arena'),
('Hollywood Bowl', '2301 N Highland Ave', 'Los Angeles', 'CA', '90068', 17500, 'amphitheater'),
('Red Rocks Amphitheatre', '18300 W Alameda Pkwy', 'Morrison', 'CO', '80465', 9525, 'amphitheater'),
('The Comedy Cellar', '117 MacDougal St', 'New York', 'NY', '10012', 300, 'club'),
('Soldier Field', '1410 Special Olympics Dr', 'Chicago', 'IL', '60605', 61500, 'stadium'),
('Beacon Theatre', '2124 Broadway', 'New York', 'NY', '10023', 2894, 'theater');

INSERT INTO Promoters (company_name, contact_name, email, phone) VALUES
('Live Nation Entertainment', 'Michael Rapino', 'contact@livenation.com', '310-867-7000'),
('AEG Presents', 'Jay Marciano', 'info@aegpresents.com', '213-763-7800'),
('Ticketmaster', 'David Marcus', 'support@ticketmaster.com', '800-653-8000'),
('Local Events Group', 'Sarah Johnson', 'sarah@localevents.com', '555-0100'),
('Campus Productions', 'Mike Chen', 'mike@campusprod.com', '555-0200');

INSERT INTO Customers (first_name, last_name, email, phone, registration_date) VALUES
('John', 'Smith', 'john.smith@email.com', '555-0101', '2024-01-15'),
('Emily', 'Johnson', 'emily.j@email.com', '555-0102', '2024-01-20'),
('Michael', 'Williams', 'michael.w@email.com', '555-0103', '2024-02-01'),
('Sarah', 'Brown', 'sarah.brown@email.com', '555-0104', '2024-02-15'),
('David', 'Jones', 'david.jones@email.com', '555-0105', '2024-03-01'),
('Jessica', 'Garcia', 'jessica.g@email.com', '555-0106', '2024-03-10'),
('James', 'Martinez', 'james.m@email.com', '555-0107', '2024-03-15'),
('Lisa', 'Rodriguez', 'lisa.r@email.com', '555-0108', '2024-04-01'),
('Robert', 'Wilson', 'robert.w@email.com', '555-0109', '2024-04-10'),
('Jennifer', 'Lee', 'jennifer.lee@email.com', '555-0110', '2024-04-15');

INSERT INTO TicketTypes (type_name, price_multiplier) VALUES
('General Admission', 1.00),
('VIP', 2.00),
('Premium', 1.50),
('Student', 0.75),
('Senior', 0.80);

INSERT INTO Events (event_name, description, event_date, event_time, duration_minutes, venue_id, category_id, total_capacity, tickets_sold, base_price, status) VALUES
('Taylor Swift: The Eras Tour', 'Pop superstar Taylor Swift performs her greatest hits', '2025-06-15', '19:30:00', 180, 1, 1, 20000, 18500, 150.00, 'upcoming'),
('Lakers vs Celtics', 'NBA Championship game', '2025-05-20', '20:00:00', 150, 5, 2, 61500, 55000, 85.00, 'upcoming'),
('Hamilton Musical', 'Award-winning Broadway musical', '2025-04-10', '19:00:00', 165, 6, 3, 2894, 2500, 120.00, 'upcoming'),
('Dave Chappelle Live', 'Stand-up comedy special', '2025-03-25', '20:00:00', 90, 4, 4, 300, 280, 75.00, 'upcoming'),
('Coachella 2025', 'Three-day music festival', '2025-04-18', '12:00:00', 720, 2, 5, 17500, 15000, 450.00, 'upcoming'),
('Red Hot Chili Peppers', 'Rock concert at Red Rocks', '2025-07-04', '19:00:00', 120, 3, 1, 9525, 8000, 95.00, 'upcoming'),
('Coldplay World Tour', 'Stadium rock concert', '2025-08-15', '19:30:00', 150, 1, 1, 20000, 12000, 125.00, 'upcoming'),
('US Open Tennis Finals', 'Championship tennis match', '2025-09-10', '13:00:00', 240, 5, 2, 61500, 40000, 200.00, 'upcoming'),
('Phantom of the Opera', 'Classic musical performance', '2025-05-05', '19:30:00', 150, 6, 3, 2894, 1800, 95.00, 'upcoming'),
('John Mulaney Comedy Night', 'Stand-up comedy show', '2025-06-01', '21:00:00', 75, 4, 4, 300, 250, 65.00, 'upcoming'),
('ATEEZ World Tour: The Fellowship', 'K-pop group ATEEZ live in concert', '2025-07-20', '19:00:00', 150, 1, 1, 20000, 16000, 135.00, 'upcoming'),
('SEVENTEEN Follow Again Tour', 'K-pop sensation SEVENTEEN performs latest hits', '2025-08-28', '19:30:00', 180, 2, 1, 17500, 17000, 145.00, 'upcoming');

INSERT INTO EventPromoters (event_id, promoter_id) VALUES
(1, 1), (1, 3),  -- Taylor Swift promoted by Live Nation and Ticketmaster
(2, 2),          -- Lakers game by AEG
(3, 1),          -- Hamilton by Live Nation
(4, 4),          -- Dave Chappelle by Local Events
(5, 1), (5, 2),  -- Coachella by Live Nation and AEG
(6, 2),          -- Red Hot Chili Peppers by AEG
(7, 1),          -- Coldplay by Live Nation
(8, 3),          -- US Open by Ticketmaster
(9, 1),          -- Phantom by Live Nation
(10, 4),         -- John Mulaney by Local Events
(11, 1),         -- ATEEZ by Live Nation
(12, 1);         -- SEVENTEEN by Live Nation

INSERT INTO Tickets (event_id, customer_id, ticket_type_id, price, seat_section, seat_number, status) VALUES
-- Taylor Swift tickets
(1, 1, 2, 300.00, 'Floor', 'A-15', 'confirmed'),
(1, 2, 1, 150.00, 'Section 200', '200-45', 'confirmed'),
(1, 3, 3, 225.00, 'Lower Bowl', '100-30', 'confirmed'),
-- Lakers tickets
(2, 4, 1, 85.00, 'Upper Deck', '300-120', 'confirmed'),
(2, 5, 2, 170.00, 'Courtside', 'CS-5', 'confirmed'),
(2, 6, 4, 63.75, 'Student Section', 'STU-50', 'confirmed'),
-- Hamilton tickets
(3, 7, 1, 120.00, 'Orchestra', 'O-22', 'confirmed'),
(3, 8, 3, 180.00, 'Premium Orchestra', 'PO-10', 'confirmed'),
-- Dave Chappelle tickets
(4, 9, 1, 75.00, 'General', 'GA-45', 'confirmed'),
(4, 10, 2, 150.00, 'VIP Front', 'VIP-5', 'confirmed'),
-- Coachella tickets
(5, 1, 1, 450.00, '3-Day Pass', 'GA', 'confirmed'),
(5, 3, 2, 900.00, 'VIP 3-Day', 'VIP', 'confirmed'),
-- More tickets for various events
(6, 2, 1, 95.00, 'General', 'GA-200', 'confirmed'),
(7, 4, 3, 187.50, 'Lower Level', '110-35', 'confirmed'),
(8, 5, 1, 200.00, 'Grandstand', 'GS-100', 'confirmed'),
(9, 6, 4, 71.25, 'Balcony', 'BAL-50', 'confirmed'),
(10, 7, 1, 65.00, 'General', 'GA-30', 'confirmed'),
-- ATEEZ tickets
(11, 1, 2, 270.00, 'Floor', 'F-10', 'confirmed'),
(11, 2, 1, 135.00, 'Section 100', '100-25', 'confirmed'),
-- SEVENTEEN tickets
(12, 3, 2, 290.00, 'VIP Floor', 'VIP-8', 'confirmed'),
(12, 4, 1, 145.00, 'Lower Bowl', 'LB-40', 'confirmed');

-- success message
SELECT 'Sample data inserted successfully!' AS message;
SELECT 'Total events: ' || COUNT(*) FROM Events;
SELECT 'Total venues: ' || COUNT(*) FROM Venues;
SELECT 'Total customers: ' || COUNT(*) FROM Customers;
SELECT 'Total tickets sold: ' || COUNT(*) FROM Tickets;