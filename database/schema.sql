-- Navratri AI Stylist Database Schema
-- Compatible with MySQL (InnoDB, utf8mb4) and SQLite

-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 2. Admins Table
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    role VARCHAR(50) DEFAULT 'superadmin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 3. Outfits Catalog Table
CREATE TABLE IF NOT EXISTS outfits (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    outfit_name VARCHAR(200) NOT NULL,
    gender_compatibility VARCHAR(50) NOT NULL, -- 'Male', 'Female', 'Unisex'
    outfit_category VARCHAR(100) NOT NULL,     -- 'Traditional', 'Indo-Western', 'Western', 'Fusion'
    primary_colour VARCHAR(50) NOT NULL,
    secondary_colour VARCHAR(50) DEFAULT '',
    compatible_navratri_colours TEXT NOT NULL, -- comma-separated list of compatible Navratri colours
    suitable_navratri_days VARCHAR(100) DEFAULT '1,2,3,4,5,6,7,8,9',
    suitable_events TEXT NOT NULL,             -- e.g. 'Traditional Garba, Dandiya Night, College Navratri'
    suitable_venues TEXT NOT NULL,             -- e.g. 'Outdoor Ground, Open-Air Festival, Indoor Hall'
    min_price DECIMAL(10, 2) NOT NULL,
    max_price DECIMAL(10, 2) NOT NULL,
    fashion_style VARCHAR(100) NOT NULL,       -- 'Simple and Elegant', 'Traditional Gujarati', etc.
    comfort_level VARCHAR(100) NOT NULL,       -- 'Lightweight and Comfortable', 'Regular Comfort', etc.
    fabric_type VARCHAR(100) NOT NULL,         -- 'Cotton', 'Silk', 'Georgette', 'Chiffon', 'Rayon', etc.
    embroidery_level VARCHAR(100) NOT NULL,    -- 'Mirror Work', 'Kutch Embroidery', 'Light', 'Heavy'
    recommended_accessories TEXT NOT NULL,     -- comma-separated or JSON list of matching accessories
    description TEXT,
    image_path VARCHAR(255) NOT NULL,
    is_available TINYINT(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 4. Navratri Colour Calendar Table
CREATE TABLE IF NOT EXISTS navratri_calendar (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    festival_year INT NOT NULL,
    navratri_day INT NOT NULL,                 -- 1 to 9
    colour_name VARCHAR(50) NOT NULL,
    colour_hex VARCHAR(10) NOT NULL,
    description VARCHAR(255) DEFAULT '',
    source_reference VARCHAR(255) DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE(festival_year, navratri_day)
);

-- 5. Outfit Recommendations Session Table
CREATE TABLE IF NOT EXISTS outfit_recommendations (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NULL,
    festival_year INT NOT NULL,
    navratri_day INT NOT NULL,
    gender VARCHAR(50) NOT NULL,
    outfit_type VARCHAR(100) NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    venue VARCHAR(100) NOT NULL,
    budget_category VARCHAR(100) NOT NULL,
    min_budget DECIMAL(10, 2) NOT NULL,
    max_budget DECIMAL(10, 2) NOT NULL,
    preferred_colour VARCHAR(50) NOT NULL,
    fashion_style VARCHAR(100) NOT NULL,
    comfort_preference VARCHAR(100) NOT NULL,
    weather_preference VARCHAR(100) DEFAULT 'Normal Weather',
    additional_preferences TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 6. Recommendation Items Table (Ranked Results)
CREATE TABLE IF NOT EXISTS recommendation_items (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    recommendation_id INTEGER NOT NULL,
    outfit_id INTEGER NOT NULL,
    rank_position INT NOT NULL,
    compatibility_score DECIMAL(5, 2) NOT NULL,
    explanation TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (recommendation_id) REFERENCES outfit_recommendations(id) ON DELETE CASCADE,
    FOREIGN KEY (outfit_id) REFERENCES outfits(id) ON DELETE CASCADE
);

-- 7. Favorite Outfits Table
CREATE TABLE IF NOT EXISTS favorite_outfits (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    outfit_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, outfit_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (outfit_id) REFERENCES outfits(id) ON DELETE CASCADE
);

-- 8. User Feedback Table
CREATE TABLE IF NOT EXISTS user_feedback (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NULL,
    recommendation_id INTEGER NULL,
    outfit_id INTEGER NOT NULL,
    rating INT NOT NULL CHECK(rating >= 1 AND rating <= 5),
    feedback_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (recommendation_id) REFERENCES outfit_recommendations(id) ON DELETE SET NULL,
    FOREIGN KEY (outfit_id) REFERENCES outfits(id) ON DELETE CASCADE
);

-- 9. Recommendation Settings Table
CREATE TABLE IF NOT EXISTS recommendation_settings (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    setting_key VARCHAR(100) NOT NULL UNIQUE,
    setting_value VARCHAR(255) NOT NULL,
    description VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 10. Model Versions Table
CREATE TABLE IF NOT EXISTS model_versions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    version_tag VARCHAR(50) NOT NULL UNIQUE,
    algorithm_name VARCHAR(100) NOT NULL,
    n_samples INT NOT NULL,
    precision_at_5 DECIMAL(5, 4),
    recall_at_5 DECIMAL(5, 4),
    ndcg_at_5 DECIMAL(5, 4),
    notes TEXT,
    is_active TINYINT(1) DEFAULT 1,
    trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
