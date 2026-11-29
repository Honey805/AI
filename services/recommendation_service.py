"""
Recommendation Orchestration and Persistence Service.
Interfaces between Flask routes, the ML recommendation engine, and relational database storage.
"""
import json
import pandas as pd
from services.db import query_all, query_one, execute_insert, execute_update
from services.outfit_service import get_recommender
from services.calendar_service import get_day_color
from ml.recommend import parse_accessories

def get_recommendation_weights():
    """Retrieves dynamic algorithm weights from database settings."""
    rows = query_all("SELECT setting_key, setting_value FROM recommendation_settings")
    weights = {}
    for r in rows:
        try:
            weights[r['setting_key']] = float(r['setting_value'])
        except ValueError:
            pass
    return weights

def update_recommendation_weights(weights_dict):
    """Updates algorithm weights via admin settings."""
    for key, val in weights_dict.items():
        execute_update(
            "UPDATE recommendation_settings SET setting_value = %s WHERE setting_key = %s",
            (str(val), key)
        )

def generate_and_save_recommendations(user_prefs, user_id=None):
    """
    Executes ML recommendation pipeline and persists the query and ranked results.
    """
    # 1. Look up official day color if not supplied
    if not user_prefs.get('day_colour'):
        day_entry = get_day_color(user_prefs.get('festival_year', 2026), user_prefs.get('navratri_day', 1))
        user_prefs['day_colour'] = day_entry['colour_name']

    # 2. Get weights and run recommender
    weights = get_recommendation_weights()
    recommender = get_recommender()
    result = recommender.recommend(user_prefs, weights=weights, top_k=5)

    # 3. Store recommendation session in DB
    rec_id = execute_insert(
        """INSERT INTO outfit_recommendations 
           (user_id, festival_year, navratri_day, gender, outfit_type, event_type, venue,
            budget_category, min_budget, max_budget, preferred_colour, fashion_style,
            comfort_preference, weather_preference, additional_preferences)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (
            user_id, int(user_prefs.get('festival_year', 2026)), int(user_prefs.get('navratri_day', 1)),
            user_prefs.get('gender', 'Unisex'), user_prefs.get('outfit_type', 'Traditional'),
            user_prefs.get('event_type', 'Traditional Garba'), user_prefs.get('venue', 'Outdoor Ground'),
            user_prefs.get('budget_tier', 'Standard'), float(user_prefs.get('min_budget', 0)),
            float(user_prefs.get('max_budget', 5000)), user_prefs.get('preferred_colour', 'Day Colour'),
            user_prefs.get('fashion_style', 'Traditional Gujarati'), user_prefs.get('comfort_preference', 'Regular Comfort'),
            user_prefs.get('weather_preference', 'Normal Weather'),
            json.dumps(user_prefs.get('additional_preferences', {}))
        )
    )

    # 4. Save ranked items
    for idx, item in enumerate(result['recommendations'], start=1):
        explanation_text = " | ".join(item['explanations'])
        execute_insert(
            """INSERT INTO recommendation_items 
               (recommendation_id, outfit_id, rank_position, compatibility_score, explanation)
               VALUES (%s, %s, %s, %s, %s)""",
            (rec_id, item['outfit']['id'], idx, item['compatibility_score'], explanation_text)
        )

    result['recommendation_id'] = rec_id
    result['user_prefs'] = user_prefs
    return result

def get_recommendation_by_id(rec_id):
    session = query_one("SELECT * FROM outfit_recommendations WHERE id = %s", (rec_id,))
    if not session:
        return None
    
    items = query_all(
        """SELECT ri.*, o.outfit_name, o.gender_compatibility, o.outfit_category, o.primary_colour,
                  o.secondary_colour, o.min_price, o.max_price, o.fashion_style, o.comfort_level,
                  o.fabric_type, o.embroidery_level, o.recommended_accessories, o.description,
                  o.image_path, o.suitable_events, o.suitable_venues
           FROM recommendation_items ri
           JOIN outfits o ON ri.outfit_id = o.id
           WHERE ri.recommendation_id = %s
           ORDER BY ri.rank_position ASC""",
        (rec_id,)
    )

    formatted_items = []
    for item in items:
        # Re-parse explanation bullets
        explanations = [e.strip() for e in item['explanation'].split(' | ') if e.strip()]
        
        # Accessory cards and bundle price
        accessories, acc_cost = parse_accessories(item.get('recommended_accessories', ''))

        formatted_items.append({
            'outfit': item,
            'compatibility_score': float(item['compatibility_score']),
            'explanations': explanations,
            'accessories': accessories,
            'estimated_accessory_cost': acc_cost,
            'total_bundle_cost': round(float(item['max_price']) + acc_cost, 2)
        })

    return {
        'session': session,
        'recommendations': formatted_items
    }

def get_user_recommendations(user_id, limit=20):
    return query_all(
        """SELECT * FROM outfit_recommendations 
           WHERE user_id = %s 
           ORDER BY id DESC LIMIT %s""",
        (user_id, limit)
    )

def toggle_favorite(user_id, outfit_id):
    fav = query_one("SELECT id FROM favorite_outfits WHERE user_id = %s AND outfit_id = %s", (user_id, outfit_id))
    if fav:
        execute_update("DELETE FROM favorite_outfits WHERE id = %s", (fav['id'],))
        return False
    else:
        execute_insert("INSERT INTO favorite_outfits (user_id, outfit_id) VALUES (%s, %s)", (user_id, outfit_id))
        return True

def is_favorite(user_id, outfit_id):
    if not user_id:
        return False
    fav = query_one("SELECT id FROM favorite_outfits WHERE user_id = %s AND outfit_id = %s", (user_id, outfit_id))
    return bool(fav)

def get_user_favorites(user_id):
    return query_all(
        """SELECT o.*, f.created_at as favorited_at 
           FROM favorite_outfits f
           JOIN outfits o ON f.outfit_id = o.id
           WHERE f.user_id = %s
           ORDER BY f.id DESC""",
        (user_id,)
    )

def add_user_feedback(user_id, outfit_id, rec_id, rating, feedback_text):
    return execute_insert(
        """INSERT INTO user_feedback 
           (user_id, outfit_id, recommendation_id, rating, feedback_text)
           VALUES (%s, %s, %s, %s, %s)""",
        (user_id, outfit_id, rec_id, int(rating), feedback_text)
    )

def get_all_feedback(limit=50):
    return query_all(
        """SELECT uf.*, o.outfit_name, o.image_path, u.username, u.full_name
           FROM user_feedback uf
           JOIN outfits o ON uf.outfit_id = o.id
           LEFT JOIN users u ON uf.user_id = u.id
           ORDER BY uf.id DESC LIMIT %s""",
        (limit,)
    )

def get_feedback_for_user(user_id):
    return query_all(
        """SELECT uf.*, o.outfit_name, o.image_path
           FROM user_feedback uf
           JOIN outfits o ON uf.outfit_id = o.id
           WHERE uf.user_id = %s
           ORDER BY uf.id DESC""",
        (user_id,)
    )
