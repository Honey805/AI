"""
Outfit Catalog Service.
Handles CRUD operations, catalog queries, filtering, and similar outfit retrieval.
"""
import pandas as pd
from services.db import query_all, query_one, execute_insert, execute_update
from ml.recommend import NavratriRecommender

# Cache recommender instance for efficient similar outfits lookup
_recommender_cache = None

def get_recommender():
    global _recommender_cache
    if _recommender_cache is None:
        rows = query_all("SELECT * FROM outfits")
        df = pd.DataFrame(rows)
        _recommender_cache = NavratriRecommender().initialize(df)
    return _recommender_cache

def reload_recommender_cache():
    global _recommender_cache
    rows = query_all("SELECT * FROM outfits")
    df = pd.DataFrame(rows)
    _recommender_cache = NavratriRecommender().initialize(df)
    return _recommender_cache

def get_all_outfits(category=None, gender=None, search=None, is_available=None, limit=200):
    query = "SELECT * FROM outfits WHERE 1=1"
    params = []
    
    if category:
        query += " AND outfit_category = %s"
        params.append(category)
    if gender:
        query += " AND gender_compatibility = %s"
        params.append(gender)
    if is_available is not None:
        query += " AND is_available = %s"
        params.append(is_available)
    if search:
        query += " AND (outfit_name LIKE %s OR primary_colour LIKE %s OR fabric_type LIKE %s)"
        term = f"%{search}%"
        params.extend([term, term, term])
        
    query += " ORDER BY id DESC LIMIT %s"
    params.append(limit)
    return query_all(query, tuple(params))

def get_outfit_by_id(outfit_id):
    return query_one("SELECT * FROM outfits WHERE id = %s", (outfit_id,))

def get_featured_outfits(limit=6):
    return query_all(
        "SELECT * FROM outfits WHERE is_available = 1 ORDER BY id ASC LIMIT %s",
        (limit,)
    )

def create_outfit(data):
    sql = """
        INSERT INTO outfits 
        (outfit_name, gender_compatibility, outfit_category, primary_colour, secondary_colour,
         compatible_navratri_colours, suitable_navratri_days, suitable_events, suitable_venues,
         min_price, max_price, fashion_style, comfort_level, fabric_type, embroidery_level,
         recommended_accessories, description, image_path, is_available)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        data['outfit_name'], data['gender_compatibility'], data['outfit_category'],
        data['primary_colour'], data.get('secondary_colour', ''),
        data.get('compatible_navratri_colours', data['primary_colour']),
        data.get('suitable_navratri_days', '1,2,3,4,5,6,7,8,9'),
        data.get('suitable_events', 'Traditional Garba, Dandiya Night'),
        data.get('suitable_venues', 'Outdoor Ground, Open-Air Festival'),
        float(data['min_price']), float(data['max_price']),
        data['fashion_style'], data['comfort_level'],
        data['fabric_type'], data.get('embroidery_level', 'Minimal Accents'),
        data.get('recommended_accessories', 'Traditional Mojari, Dandiya Sticks'),
        data.get('description', ''),
        data.get('image_path', 'images/placeholders/default_outfit.svg'),
        int(data.get('is_available', 1))
    )
    new_id = execute_insert(sql, params)
    reload_recommender_cache()
    return new_id

def update_outfit(outfit_id, data):
    sql = """
        UPDATE outfits SET
        outfit_name = %s, gender_compatibility = %s, outfit_category = %s,
        primary_colour = %s, secondary_colour = %s, compatible_navratri_colours = %s,
        suitable_navratri_days = %s, suitable_events = %s, suitable_venues = %s,
        min_price = %s, max_price = %s, fashion_style = %s, comfort_level = %s,
        fabric_type = %s, embroidery_level = %s, recommended_accessories = %s,
        description = %s, is_available = %s
        WHERE id = %s
    """
    params = (
        data['outfit_name'], data['gender_compatibility'], data['outfit_category'],
        data['primary_colour'], data.get('secondary_colour', ''),
        data.get('compatible_navratri_colours', data['primary_colour']),
        data.get('suitable_navratri_days', '1,2,3,4,5,6,7,8,9'),
        data.get('suitable_events', 'Traditional Garba'),
        data.get('suitable_venues', 'Outdoor Ground'),
        float(data['min_price']), float(data['max_price']),
        data['fashion_style'], data['comfort_level'],
        data['fabric_type'], data.get('embroidery_level', 'Minimal Accents'),
        data.get('recommended_accessories', ''),
        data.get('description', ''),
        int(data.get('is_available', 1)),
        outfit_id
    )
    execute_update(sql, params)
    reload_recommender_cache()

def update_outfit_image(outfit_id, image_rel_path):
    execute_update("UPDATE outfits SET image_path = %s WHERE id = %s", (image_rel_path, outfit_id))
    reload_recommender_cache()

def toggle_outfit_availability(outfit_id):
    outfit = get_outfit_by_id(outfit_id)
    if outfit:
        new_val = 0 if outfit['is_available'] == 1 else 1
        execute_update("UPDATE outfits SET is_available = %s WHERE id = %s", (new_val, outfit_id))
        reload_recommender_cache()
        return new_val
    return None

def delete_outfit(outfit_id):
    execute_update("DELETE FROM outfits WHERE id = %s", (outfit_id,))
    reload_recommender_cache()

def get_similar_outfits(outfit_id, top_n=4):
    rec = get_recommender()
    return rec.find_similar(outfit_id, top_n=top_n)
