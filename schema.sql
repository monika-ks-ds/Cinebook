USE MovieTicketDB;

-- Drop and recreate with theatre column
DROP TABLE IF EXISTS bookings;

CREATE TABLE bookings (
    booking_id    INT PRIMARY KEY AUTO_INCREMENT,
    customer_name VARCHAR(100) NOT NULL,
    phone         VARCHAR(15),
    movie         VARCHAR(100),
    theatre       VARCHAR(100),
    show_time     VARCHAR(20),
    show_date     DATE,
    seats         VARCHAR(200),
    seat_type     ENUM('Regular','Premium','VIP'),
    total_amount  DECIMAL(10,2),
    status        ENUM('Confirmed','Cancelled') DEFAULT 'Confirmed',
    booked_at     DATETIME DEFAULT NOW()
);
