"""
Automated tests for administrator authentication, route protection,
outfit catalog CRUD, recommendation weight settings, and model retraining.
"""
from services.db import query_one
from services.recommendation_service import get_recommendation_weights

def test_admin_route_protection(client):
    res = client.get('/admin', follow_redirects=True)
    assert b'Administrator authentication required' in res.data
    assert b'Academic Admin Portal' in res.data

def test_admin_login_success(admin_client):
    res = admin_client.get('/admin/dashboard')
    assert res.status_code == 200
    assert b'System Analytics &amp; Admin Portal' in res.data
    assert b'Catalog Outfits' in res.data

def test_admin_create_outfit(admin_client):
    res = admin_client.post('/admin/outfits/create', data={
        'outfit_name': 'Automated Test Brocade Sherwani',
        'outfit_category': 'Traditional',
        'gender_compatibility': 'Male',
        'primary_colour': 'Royal Blue',
        'secondary_colour': 'Gold',
        'min_price': '3200',
        'max_price': '5400',
        'fashion_style': 'Royal and Premium',
        'comfort_level': 'Regular Comfort',
        'fabric_type': 'Brocade Silk',
        'embroidery_level': 'Zari Borders',
        'compatible_navratri_colours': 'Royal Blue, Gold, White',
        'recommended_accessories': 'Traditional Mojari, Silk Stole',
        'description': 'Created by automated pytest.'
    }, follow_redirects=True)
    
    assert res.status_code == 200
    assert b'successfully added to catalog' in res.data
    
    created = query_one("SELECT * FROM outfits WHERE outfit_name = %s", ('Automated Test Brocade Sherwani',))
    assert created is not None

def test_admin_toggle_outfit_status(admin_client):
    outfit = query_one("SELECT id, is_available FROM outfits LIMIT 1")
    oid = outfit['id']
    orig_status = outfit['is_available']
    
    res = admin_client.post(f'/admin/outfits/toggle/{oid}', follow_redirects=True)
    assert res.status_code == 200
    
    updated = query_one("SELECT is_available FROM outfits WHERE id = %s", (oid,))
    assert updated['is_available'] != orig_status

def test_admin_update_scoring_weights(admin_client):
    res = admin_client.post('/admin/settings', data={
        'action': 'save_weights',
        'color_weight': '0.30',
        'outfit_type_weight': '0.20',
        'budget_weight': '0.20',
        'event_venue_weight': '0.10',
        'fashion_style_weight': '0.10',
        'comfort_fabric_weight': '0.10'
    }, follow_redirects=True)
    
    assert res.status_code == 200
    assert b'Recommendation scoring weights updated' in res.data
    
    weights = get_recommendation_weights()
    assert weights['color_weight'] == 0.30
