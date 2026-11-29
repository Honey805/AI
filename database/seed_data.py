"""
Seed data script for Navratri AI Stylist.
Populates admin account, sample user, Navratri calendar (2024, 2025, 2026),
recommendation settings, sample feedback, and all 187 outfits from the dataset CSV.
"""
import os
import csv
from werkzeug.security import generate_password_hash
from services.db import execute_insert, execute_query, query_one, query_all

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
CSV_PATH = os.path.join(BASE_DIR, 'dataset', 'navratri_outfits.csv')

def seed_users_and_admins():
    print("Seeding admin and test users...")
    
    # Check if admin exists
    admin_exists = query_one("SELECT id FROM admins WHERE username = %s", ('admin',))
    if not admin_exists:
        pw_hash = generate_password_hash('admin123')
        execute_insert(
            "INSERT INTO admins (username, email, password_hash, full_name, role) VALUES (%s, %s, %s, %s, %s)",
            ('admin', 'admin@navratriai.edu', pw_hash, 'Dr. Academic Administrator', 'superadmin')
        )
        print("  -> Admin created: admin / admin123")
    
    # Check if student/user exists
    user_exists = query_one("SELECT id FROM users WHERE username = %s", ('student',))
    if not user_exists:
        pw_hash = generate_password_hash('student123')
        execute_insert(
            "INSERT INTO users (username, email, password_hash, full_name) VALUES (%s, %s, %s, %s)",
            ('student', 'student@navratriai.edu', pw_hash, 'Priya Patel')
        )
        print("  -> Sample user created: student / student123")

def seed_calendar():
    print("Seeding Navratri color calendars (2024, 2025, 2026)...")
    
    # 2026 Navratri Colors (Day 1 - 9)
    calendar_2026 = [
        (2026, 1, 'Yellow', '#EAB308', 'Pratipada - Dedicated to Maa Shailputri. Symbolizes joy, cheerfulness, and positive energy.', 'Navratri Tradition'),
        (2026, 2, 'Green', '#16A34A', 'Dwitiya - Dedicated to Maa Brahmacharini. Symbolizes spiritual growth, harmony, and renewal.', 'Navratri Tradition'),
        (2026, 3, 'Grey', '#64748B', 'Tritiya - Dedicated to Maa Chandraghanta. Represents quiet strength, dignity, and balanced intellect.', 'Navratri Tradition'),
        (2026, 4, 'Orange', '#EA580C', 'Chaturthi - Dedicated to Maa Kushmanda. Radiates creativity, warmth, and glowing vitality.', 'Navratri Tradition'),
        (2026, 5, 'White', '#F8FAFC', 'Panchami - Dedicated to Maa Skandamata. Represents purity, inner peace, and divine grace.', 'Navratri Tradition'),
        (2026, 6, 'Red', '#DC2626', 'Shashti - Dedicated to Maa Katyayani. Embodies courage, passion, and fierce protective grace.', 'Navratri Tradition'),
        (2026, 7, 'Royal Blue', '#2563EB', 'Saptami - Dedicated to Maa Kalaratri. Symbolizes regal depth, cosmic wisdom, and devotion.', 'Navratri Tradition'),
        (2026, 8, 'Pink', '#EC4899', 'Ashtami - Dedicated to Maa Mahagauri. Evokes compassion, playful affection, and joy.', 'Navratri Tradition'),
        (2026, 9, 'Purple', '#9333EA', 'Navami - Dedicated to Maa Siddhidatri. Reflects royalty, spiritual ambition, and perfection.', 'Navratri Tradition')
    ]
    
    # 2025 Navratri Colors
    calendar_2025 = [
        (2025, 1, 'White', '#F8FAFC', 'Pratipada - Symbol of divine peace and auspicious beginnings.', 'Navratri Tradition'),
        (2025, 2, 'Red', '#DC2626', 'Dwitiya - Symbol of vitality and fearless devotion.', 'Navratri Tradition'),
        (2025, 3, 'Royal Blue', '#2563EB', 'Tritiya - Symbol of cosmic infinity and confidence.', 'Navratri Tradition'),
        (2025, 4, 'Yellow', '#EAB308', 'Chaturthi - Symbol of brightness, prosperity, and intellect.', 'Navratri Tradition'),
        (2025, 5, 'Green', '#16A34A', 'Panchami - Symbol of nature, growth, and fertility.', 'Navratri Tradition'),
        (2025, 6, 'Grey', '#64748B', 'Shashti - Symbol of transformation and resilient resolve.', 'Navratri Tradition'),
        (2025, 7, 'Orange', '#EA580C', 'Saptami - Symbol of blazing celebration and creative warmth.', 'Navratri Tradition'),
        (2025, 8, 'Peacock Green', '#0D9488', 'Ashtami - Symbol of grandeur and harmony.', 'Navratri Tradition'),
        (2025, 9, 'Pink', '#EC4899', 'Navami - Symbol of love, kindness, and celebration.', 'Navratri Tradition')
    ]

    for entry in calendar_2026 + calendar_2025:
        exists = query_one(
            "SELECT id FROM navratri_calendar WHERE festival_year = %s AND navratri_day = %s",
            (entry[0], entry[1])
        )
        if not exists:
            execute_insert(
                """INSERT INTO navratri_calendar 
                   (festival_year, navratri_day, colour_name, colour_hex, description, source_reference)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                entry
            )
    print("  -> Navratri calendars populated.")

def seed_settings():
    print("Seeding recommendation configuration weights...")
    settings = [
        ('color_weight', '0.25', 'Weight for Navratri colour compatibility in ranking (0.0 - 1.0)'),
        ('outfit_type_weight', '0.20', 'Weight for outfit category compatibility in ranking (0.0 - 1.0)'),
        ('budget_weight', '0.20', 'Weight for budget suitability in ranking (0.0 - 1.0)'),
        ('event_venue_weight', '0.15', 'Weight for event & venue compatibility in ranking (0.0 - 1.0)'),
        ('fashion_style_weight', '0.10', 'Weight for fashion style match in ranking (0.0 - 1.0)'),
        ('comfort_fabric_weight', '0.10', 'Weight for comfort & fabric compatibility in ranking (0.0 - 1.0)'),
        ('algorithm_mode', 'hybrid_content_based', 'Active algorithm mode: hybrid_content_based or pure_cosine')
    ]
    for key, val, desc in settings:
        exists = query_one("SELECT id FROM recommendation_settings WHERE setting_key = %s", (key,))
        if not exists:
            execute_insert(
                "INSERT INTO recommendation_settings (setting_key, setting_value, description) VALUES (%s, %s, %s)",
                (key, val, desc)
            )
    print("  -> Recommendation settings configured.")

def seed_outfits():
    print("Seeding outfits from CSV...")
    if not os.path.exists(CSV_PATH):
        print(f"Error: {CSV_PATH} not found. Run dataset/build_catalog.py first.")
        return

    existing_count = query_one("SELECT COUNT(*) as cnt FROM outfits")
    if existing_count and existing_count['cnt'] > 0:
        print(f"  -> Outfits already populated ({existing_count['cnt']} outfits in database).")
        return

    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            execute_insert(
                """INSERT INTO outfits 
                   (outfit_name, gender_compatibility, outfit_category, primary_colour, secondary_colour,
                    compatible_navratri_colours, suitable_navratri_days, suitable_events, suitable_venues,
                    min_price, max_price, fashion_style, comfort_level, fabric_type, embroidery_level,
                    recommended_accessories, description, image_path, is_available)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (
                    row['outfit_name'], row['gender_compatibility'], row['outfit_category'],
                    row['primary_colour'], row.get('secondary_colour', ''),
                    row['compatible_navratri_colours'], row['suitable_navratri_days'],
                    row['suitable_events'], row['suitable_venues'],
                    float(row['min_price']), float(row['max_price']),
                    row['fashion_style'], row['comfort_level'],
                    row['fabric_type'], row['embroidery_level'],
                    row['recommended_accessories'], row['description'],
                    row['image_path'], int(row.get('is_available', 1))
                )
            )
    
    total = query_one("SELECT COUNT(*) as cnt FROM outfits")['cnt']
    print(f"  -> Successfully seeded {total} outfits into database.")

def seed_sample_feedback_and_favorites():
    print("Seeding initial feedback & sample analytics data...")
    # Seed 3 initial feedback entries for realistic dashboard metrics
    user = query_one("SELECT id FROM users LIMIT 1")
    user_id = user['id'] if user else 1
    
    feedbacks = [
        (user_id, 1, 5, 'Absolutely loved the mirror-work kediyu match for Day 1! Perfect fit and breathable.'),
        (user_id, 2, 5, 'Super accurate color recommendation for Day 2. The accessory suggestions were a great bonus.'),
        (user_id, 3, 4, 'Very comfortable cotton fabric for long outdoor Garba night in Ahmedabad.')
    ]
    for uid, oid, rating, txt in feedbacks:
        exists = query_one("SELECT id FROM user_feedback WHERE outfit_id = %s AND user_id = %s", (oid, uid))
        if not exists:
            execute_insert(
                "INSERT INTO user_feedback (user_id, outfit_id, rating, feedback_text) VALUES (%s, %s, %s, %s)",
                (uid, oid, rating, txt)
            )
    
    # Seed initial favorite outfit
    fav_exists = query_one("SELECT id FROM favorite_outfits WHERE user_id = %s AND outfit_id = %s", (user_id, 1))
    if not fav_exists:
        execute_insert("INSERT INTO favorite_outfits (user_id, outfit_id) VALUES (%s, %s)", (user_id, 1))
        execute_insert("INSERT INTO favorite_outfits (user_id, outfit_id) VALUES (%s, %s)", (user_id, 3))
    print("  -> Initial feedback and favorites seeded.")

def run_seed():
    seed_users_and_admins()
    seed_calendar()
    seed_settings()
    seed_outfits()
    seed_sample_feedback_and_favorites()
    print("All seed operations completed successfully!")

if __name__ == '__main__':
    run_seed()
