CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

CREATE TABLE category (
  category_id   INT NOT NULL AUTO_INCREMENT,
  category_name VARCHAR(60) NOT NULL,
  description   VARCHAR(200) NULL,
  PRIMARY KEY (category_id),
  UNIQUE KEY uq_category_name (category_name)
) ENGINE=InnoDB;

CREATE TABLE publisher (
  publisher_id   INT NOT NULL AUTO_INCREMENT,
  publisher_name VARCHAR(100) NOT NULL,
  city           VARCHAR(60) NULL,
  contact_email  VARCHAR(100) NULL,
  PRIMARY KEY (publisher_id)
) ENGINE=InnoDB;

CREATE TABLE author (
  author_id   INT NOT NULL AUTO_INCREMENT,
  author_name VARCHAR(100) NOT NULL,
  nationality VARCHAR(50) NULL,
  PRIMARY KEY (author_id)
) ENGINE=InnoDB;

CREATE TABLE book (
  book_id          INT NOT NULL AUTO_INCREMENT,
  isbn             CHAR(13) NOT NULL,
  title            VARCHAR(150) NOT NULL,
  edition          VARCHAR(20) NULL,
  publication_year YEAR NULL,
  total_copies     INT NOT NULL DEFAULT 1,
  available_copies INT NOT NULL DEFAULT 1,
  shelf_location   VARCHAR(30) NULL,
  category_id      INT NOT NULL,
  publisher_id     INT NULL,
  PRIMARY KEY (book_id),
  UNIQUE KEY uq_book_isbn (isbn),
  CONSTRAINT fk_book_category  FOREIGN KEY (category_id)
    REFERENCES category (category_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_book_publisher FOREIGN KEY (publisher_id)
    REFERENCES publisher (publisher_id) ON UPDATE CASCADE ON DELETE SET NULL,
  CONSTRAINT chk_book_total CHECK (total_copies >= 0),
  CONSTRAINT chk_book_avail CHECK (available_copies >= 0
                                   AND available_copies <= total_copies)
) ENGINE=InnoDB;

CREATE TABLE book_author (
  book_id   INT NOT NULL,
  author_id INT NOT NULL,
  PRIMARY KEY (book_id, author_id),
  CONSTRAINT fk_ba_book   FOREIGN KEY (book_id)
    REFERENCES book (book_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_ba_author FOREIGN KEY (author_id)
    REFERENCES author (author_id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE member (
  member_id   INT NOT NULL AUTO_INCREMENT,
  full_name   VARCHAR(100) NOT NULL,
  email       VARCHAR(100) NOT NULL,
  phone       VARCHAR(15) NULL,
  address     VARCHAR(200) NULL,
  member_type ENUM('Student','Faculty','Public') NOT NULL,
  join_date   DATE NOT NULL,
  expiry_date DATE NOT NULL,
  status      ENUM('Active','Suspended','Expired') NOT NULL DEFAULT 'Active',
  PRIMARY KEY (member_id),
  UNIQUE KEY uq_member_email (email)
) ENGINE=InnoDB;

CREATE TABLE staff (
  staff_id      INT NOT NULL AUTO_INCREMENT,
  full_name     VARCHAR(100) NOT NULL,
  email         VARCHAR(100) NOT NULL,
  role          ENUM('Librarian','Administrator') NOT NULL,
  username      VARCHAR(40) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  hire_date     DATE NOT NULL,
  PRIMARY KEY (staff_id),
  UNIQUE KEY uq_staff_email (email),
  UNIQUE KEY uq_staff_username (username)
) ENGINE=InnoDB;

CREATE TABLE issue (
  issue_id    INT NOT NULL AUTO_INCREMENT,
  book_id     INT NOT NULL,
  member_id   INT NOT NULL,
  staff_id    INT NOT NULL,
  issue_date  DATE NOT NULL,
  due_date    DATE NOT NULL,
  return_date DATE NULL,
  status      ENUM('Issued','Returned','Overdue') NOT NULL DEFAULT 'Issued',
  PRIMARY KEY (issue_id),
  CONSTRAINT fk_issue_book   FOREIGN KEY (book_id)
    REFERENCES book (book_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_issue_member FOREIGN KEY (member_id)
    REFERENCES member (member_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_issue_staff  FOREIGN KEY (staff_id)
    REFERENCES staff (staff_id) ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT chk_issue_dates CHECK (due_date >= issue_date)
) ENGINE=InnoDB;

CREATE TABLE fine (
  fine_id        INT NOT NULL AUTO_INCREMENT,
  issue_id       INT NOT NULL,
  amount         DECIMAL(8,2) NOT NULL,
  fine_date      DATE NOT NULL,
  payment_status ENUM('Unpaid','Paid') NOT NULL DEFAULT 'Unpaid',
  paid_date      DATE NULL,
  PRIMARY KEY (fine_id),
  UNIQUE KEY uq_fine_issue (issue_id),
  CONSTRAINT fk_fine_issue FOREIGN KEY (issue_id)
    REFERENCES issue (issue_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT chk_fine_amount CHECK (amount >= 0)
) ENGINE=InnoDB;

CREATE TABLE reservation (
  reservation_id   INT NOT NULL AUTO_INCREMENT,
  book_id          INT NOT NULL,
  member_id        INT NOT NULL,
  reservation_date DATE NOT NULL,
  status           ENUM('Pending','Fulfilled','Cancelled') NOT NULL DEFAULT 'Pending',
  PRIMARY KEY (reservation_id),
  CONSTRAINT fk_res_book   FOREIGN KEY (book_id)
    REFERENCES book (book_id) ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_res_member FOREIGN KEY (member_id)
    REFERENCES member (member_id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;
