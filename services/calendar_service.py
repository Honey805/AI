"""
Navratri Calendar Service.
Handles year lookup, day colour queries, and calendar administrative configurations.
"""
from services.db import query_all, query_one, execute_insert, execute_update

def get_available_years():
    rows = query_all("SELECT DISTINCT festival_year FROM navratri_calendar ORDER BY festival_year DESC")
    return [r['festival_year'] for r in rows] if rows else [2026, 2025]

def get_calendar_for_year(year):
    return query_all(
        "SELECT * FROM navratri_calendar WHERE festival_year = %s ORDER BY navratri_day ASC",
        (year,)
    )

def get_day_color(year, day):
    row = query_one(
        "SELECT * FROM navratri_calendar WHERE festival_year = %s AND navratri_day = %s",
        (year, day)
    )
    if row:
        return row
    # Fallback to standard 2026 tradition if specific year/day entry missing
    standard_colors = {
        1: ('Yellow', '#EAB308'), 2: ('Green', '#16A34A'), 3: ('Grey', '#64748B'),
        4: ('Orange', '#EA580C'), 5: ('White', '#F8FAFC'), 6: ('Red', '#DC2626'),
        7: ('Royal Blue', '#2563EB'), 8: ('Pink', '#EC4899'), 9: ('Purple', '#9333EA')
    }
    col_name, col_hex = standard_colors.get(int(day), ('Yellow', '#EAB308'))
    return {
        'festival_year': year,
        'navratri_day': day,
        'colour_name': col_name,
        'colour_hex': col_hex,
        'description': f"Day {day} celebratory festive color.",
        'source_reference': 'Traditional sequence fallback'
    }

def update_or_create_day_color(year, day, color_name, color_hex, description="", source="Admin Configuration"):
    exists = query_one(
        "SELECT id FROM navratri_calendar WHERE festival_year = %s AND navratri_day = %s",
        (year, day)
    )
    if exists:
        execute_update(
            """UPDATE navratri_calendar 
               SET colour_name = %s, colour_hex = %s, description = %s, source_reference = %s
               WHERE id = %s""",
            (color_name, color_hex, description, source, exists['id'])
        )
        return exists['id']
    else:
        new_id = execute_insert(
            """INSERT INTO navratri_calendar 
               (festival_year, navratri_day, colour_name, colour_hex, description, source_reference)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (year, day, color_name, color_hex, description, source)
        )
        return new_id
