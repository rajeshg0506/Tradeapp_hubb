-- TradeApps Hub MySQL Database Schema
-- Compatible with MySQL 8.0+

CREATE DATABASE IF NOT EXISTS tradeapps_hub
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE tradeapps_hub;

-- 1. Admins table
CREATE TABLE IF NOT EXISTS admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    totp_secret VARCHAR(64) NULL,
    totp_enabled TINYINT(1) NOT NULL DEFAULT 0,
    failed_login_attempts INT NOT NULL DEFAULT 0,
    locked_until DATETIME NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_admins_username (username),
    INDEX idx_admins_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Categories table
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(120) NOT NULL UNIQUE,
    slug VARCHAR(140) NOT NULL UNIQUE,
    category_description TEXT NOT NULL,
    category_icon VARCHAR(100) NOT NULL DEFAULT 'fa-solid fa-chart-line',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_categories_slug (slug),
    INDEX idx_categories_name (category_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Applications table
CREATE TABLE IF NOT EXISTS applications (
    app_id INT AUTO_INCREMENT PRIMARY KEY,
    app_name VARCHAR(150) NOT NULL,
    slug VARCHAR(170) NOT NULL UNIQUE,
    category_id INT NOT NULL,
    description TEXT NOT NULL,
    detailed_description TEXT NULL,
    features TEXT NULL,
    advantages TEXT NULL,
    limitations TEXT NULL,
    important_notice TEXT NULL,
    logo VARCHAR(255) NOT NULL DEFAULT 'default-app.svg',
    official_website VARCHAR(500) NOT NULL,
    official_source_url VARCHAR(500) NULL,
    fee_source_url VARCHAR(500) NULL,
    regulatory_source_url VARCHAR(500) NULL,
    publisher VARCHAR(150) NULL,
    pricing_model VARCHAR(60) NOT NULL DEFAULT 'Free',
    region VARCHAR(60) NOT NULL DEFAULT 'Global',
    brokerage_charges VARCHAR(255) NULL,
    account_opening_charges VARCHAR(255) NULL,
    amc_charges VARCHAR(255) NULL,
    supported_markets VARCHAR(255) NULL,
    trading_segments VARCHAR(255) NULL,
    charting_features VARCHAR(255) NULL,
    technical_indicators VARCHAR(255) NULL,
    algo_support TINYINT(1) NOT NULL DEFAULT 0,
    api_available TINYINT(1) NOT NULL DEFAULT 0,
    api_docs_url VARCHAR(500) NULL,
    is_broker TINYINT(1) NOT NULL DEFAULT 0,
    beginner_friendly TINYINT(1) NOT NULL DEFAULT 0,
    open_source TINYINT(1) NOT NULL DEFAULT 0,
    customer_support VARCHAR(255) NULL,
    regulatory_info VARCHAR(500) NULL,
    featured TINYINT(1) NOT NULL DEFAULT 0,
    verification_status ENUM('verified', 'pending', 'needs_review', 'broken', 'unverified') NOT NULL DEFAULT 'pending',
    last_checked_at DATETIME NULL,
    verification_expiry DATE NULL,
    verification_notes TEXT NULL,
    popularity_score INT NOT NULL DEFAULT 0,
    view_count INT NOT NULL DEFAULT 0,
    click_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_applications_category
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX idx_applications_slug (slug),
    INDEX idx_applications_name (app_name),
    INDEX idx_applications_category (category_id),
    INDEX idx_applications_featured (featured),
    INDEX idx_applications_verification (verification_status),
    INDEX idx_applications_popularity (popularity_score),
    INDEX idx_applications_created (created_at),
    INDEX idx_applications_pricing (pricing_model),
    INDEX idx_applications_region (region),
    INDEX idx_applications_flags (api_available, algo_support, is_broker, beginner_friendly, open_source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Application-to-Category mapping
CREATE TABLE IF NOT EXISTS app_categories (
    app_id INT NOT NULL,
    category_id INT NOT NULL,
    PRIMARY KEY (app_id, category_id),
    CONSTRAINT fk_app_categories_app
        FOREIGN KEY (app_id) REFERENCES applications(app_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_app_categories_category
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_app_categories_category (category_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Application Downloads table
CREATE TABLE IF NOT EXISTS app_downloads (
    download_id INT AUTO_INCREMENT PRIMARY KEY,
    app_id INT NOT NULL,
    platform ENUM('Android', 'iOS', 'Windows', 'macOS', 'Web') NOT NULL,
    download_url VARCHAR(500) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_app_downloads_app_platform (app_id, platform),
    CONSTRAINT fk_app_downloads_app
        FOREIGN KEY (app_id) REFERENCES applications(app_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_app_downloads_platform (platform),
    INDEX idx_app_downloads_app (app_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Contact Messages table
CREATE TABLE IF NOT EXISTS contact_messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL,
    subject VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_contact_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Broken Link / Incorrect Info Reports table
CREATE TABLE IF NOT EXISTS broken_link_reports (
    report_id INT AUTO_INCREMENT PRIMARY KEY,
    app_id INT NOT NULL,
    reported_url VARCHAR(500) NULL,
    issue_type VARCHAR(80) NOT NULL DEFAULT 'Broken Link',
    details TEXT NOT NULL,
    reporter_email VARCHAR(150) NULL,
    status ENUM('open', 'resolved', 'dismissed') NOT NULL DEFAULT 'open',
    admin_note TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reports_app
        FOREIGN KEY (app_id) REFERENCES applications(app_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_reports_status (status),
    INDEX idx_reports_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. User Application Suggestions table
CREATE TABLE IF NOT EXISTS app_suggestions (
    suggestion_id INT AUTO_INCREMENT PRIMARY KEY,
    app_name VARCHAR(150) NOT NULL,
    category_name VARCHAR(120) NOT NULL,
    official_website VARCHAR(500) NOT NULL,
    platforms VARCHAR(180) NULL,
    description TEXT NOT NULL,
    submitter_email VARCHAR(150) NULL,
    status ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'pending',
    admin_note TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_suggestions_status (status),
    INDEX idx_suggestions_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Moderated & Email-Verified Application Reviews table
CREATE TABLE IF NOT EXISTS app_reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    app_id INT NOT NULL,
    author_name VARCHAR(100) NOT NULL,
    reviewer_email VARCHAR(150) NOT NULL,
    email_verified TINYINT(1) NOT NULL DEFAULT 0,
    verification_token VARCHAR(128) NULL,
    rating TINYINT NOT NULL,
    title VARCHAR(150) NOT NULL,
    review_text TEXT NOT NULL,
    helpful_count INT NOT NULL DEFAULT 0,
    status ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_review_app_email (app_id, reviewer_email),
    CONSTRAINT fk_reviews_app
        FOREIGN KEY (app_id) REFERENCES applications(app_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_reviews_app_status (app_id, status, email_verified),
    INDEX idx_reviews_token (verification_token),
    INDEX idx_reviews_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Review Helpful Votes table
CREATE TABLE IF NOT EXISTS review_helpful_votes (
    vote_id INT AUTO_INCREMENT PRIMARY KEY,
    review_id INT NOT NULL,
    voter_hash VARCHAR(64) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_helpful_vote (review_id, voter_hash),
    CONSTRAINT fk_helpful_review
        FOREIGN KEY (review_id) REFERENCES app_reviews(review_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. Advertisement Placements configuration table
CREATE TABLE IF NOT EXISTS ad_placements (
    placement_id INT AUTO_INCREMENT PRIMARY KEY,
    slot_key VARCHAR(40) NOT NULL UNIQUE,
    label VARCHAR(120) NOT NULL,
    ad_slot_id VARCHAR(80) NOT NULL DEFAULT '',
    enabled TINYINT(1) NOT NULL DEFAULT 1,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. Admin Activity Logs table
CREATE TABLE IF NOT EXISTS admin_activity_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    admin_id INT NULL,
    admin_username VARCHAR(80) NOT NULL,
    action VARCHAR(100) NOT NULL,
    target_type VARCHAR(60) NULL,
    target_id INT NULL,
    details TEXT NULL,
    ip_address VARCHAR(64) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_admin_logs_created (created_at),
    INDEX idx_admin_logs_action (action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. Popular Searches tracking table
CREATE TABLE IF NOT EXISTS search_queries (
    query_id INT AUTO_INCREMENT PRIMARY KEY,
    query_text VARCHAR(120) NOT NULL UNIQUE,
    search_count INT NOT NULL DEFAULT 1,
    last_searched_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_search_count (search_count DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. Admin-editable Margin Calculator Rules table (Phase A)
CREATE TABLE IF NOT EXISTS margin_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    exchange VARCHAR(40) NOT NULL,
    segment VARCHAR(80) NOT NULL,
    margin_pct DECIMAL(6, 2) NULL,
    max_leverage DECIMAL(6, 2) NULL,
    source_url VARCHAR(500) NULL,
    effective_date DATE NULL,
    notes TEXT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_margin_exchange_segment (exchange, segment),
    INDEX idx_margin_active (is_active, exchange)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 15. Dated Admin-editable Capital Gains Tax Rules table (Phase A)
CREATE TABLE IF NOT EXISTS tax_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    tax_type ENUM('STCG', 'LTCG') NOT NULL,
    asset_class VARCHAR(150) NOT NULL,
    holding_period_months INT NOT NULL DEFAULT 12,
    rate_pct DECIMAL(6, 2) NULL,
    annual_exemption DECIMAL(14, 2) NULL,
    effective_from DATE NULL,
    source_url VARCHAR(500) NULL,
    notes TEXT NULL,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_tax_type_asset (tax_type, asset_class),
    INDEX idx_tax_active (is_active, tax_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 16. Economic & Market Calendar Events table (Phase A)
CREATE TABLE IF NOT EXISTS calendar_events (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    event_type ENUM('rbi_policy', 'fo_expiry', 'market_holiday', 'results', 'other') NOT NULL DEFAULT 'other',
    title VARCHAR(200) NOT NULL,
    event_date DATE NOT NULL,
    exchange VARCHAR(60) NULL,
    description TEXT NULL,
    source_url VARCHAR(500) NULL,
    status ENUM('scheduled', 'tentative', 'completed', 'cancelled') NOT NULL DEFAULT 'scheduled',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_calendar_title_date (title, event_date),
    INDEX idx_calendar_date (event_date),
    INDEX idx_calendar_type_status (event_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
