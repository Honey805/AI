"""
Automated tests for Navratri Colour Calendar operations and admin updates.
"""
from services.calendar_service import get_day_color, update_or_create_day_color, get_calendar_for_year

def test_calendar_lookup_existing():
    day1 = get_day_color(2026, 1)
    assert day1['colour_name'] == 'Yellow'
    assert day1['colour_hex'] == '#EAB308'

def test_calendar_fallback_missing_year():
    # Looking up an unconfigured future year defaults gracefully
    future_day = get_day_color(2035, 1)
    assert future_day is not None
    assert 'colour_name' in future_day
    assert future_day['colour_name'] == 'Yellow'

def test_admin_calendar_update():
    new_id = update_or_create_day_color(2026, 3, 'Silver Pearl', '#CBD5E1', 'Updated cultural note', 'College Admin Test')
    assert new_id is not None
    
    updated = get_day_color(2026, 3)
    assert updated['colour_name'] == 'Silver Pearl'
    assert updated['colour_hex'] == '#CBD5E1'
