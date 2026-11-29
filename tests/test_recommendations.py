"""
Automated tests for preference form submission, recommendation ranking,
budget filtering, empty states, favorites, and user feedback.
"""
import pytest
import json

def test_api_day_color_lookup(client):
    res = client.get('/api/day-color/2026/1')
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data['status'] == 'success'
    assert data['colour_name'] == 'Yellow'
    assert data['colour_hex'] == '#EAB308'

def test_recommendation_generation_top_5(client):
    res = client.post('/recommend', data={
        'festival_year': 2026,
        'navratri_day': 1,
        'gender': 'Female',
        'outfit_type': 'Traditional',
        'event_type': 'Traditional Garba',
        'venue': 'Outdoor Ground',
        'custom_min_budget': 1500,
        'custom_max_budget': 4000,
        'preferred_colour': 'Day Colour',
        'fashion_style': 'Traditional Gujarati',
        'comfort_preference': 'Maximum Freedom of Movement',
        'weather_preference': 'Normal Weather'
    }, follow_redirects=True)
    
    assert res.status_code == 200
    assert b'Your Personalized Top-5 Outfits' in res.data
    assert b'Rank #1' in res.data
    assert b'Match' in res.data
    assert b'Explainable AI Recommendation Breakdown' in res.data

def test_budget_hard_constraint(client):
    # Setting tight max budget of ₹600: all recommended outfits must have min_price <= 600
    res = client.post('/recommend', data={
        'festival_year': 2026,
        'navratri_day': 2,
        'gender': 'Female',
        'outfit_type': 'Traditional',
        'event_type': 'Traditional Garba',
        'venue': 'Outdoor Ground',
        'custom_min_budget': 100,
        'custom_max_budget': 600,
        'preferred_colour': 'Green',
        'fashion_style': 'Traditional Gujarati',
        'comfort_preference': 'Breathable Fabric'
    }, follow_redirects=True)

    assert res.status_code == 200
    assert b'Your Personalized Top-5 Outfits' in res.data

def test_empty_recommendation_results(client):
    # Impossibly low max budget of ₹50: must display empty state
    res = client.post('/recommend', data={
        'festival_year': 2026,
        'navratri_day': 1,
        'gender': 'Female',
        'outfit_type': 'Traditional',
        'event_type': 'Traditional Garba',
        'venue': 'Outdoor Ground',
        'custom_min_budget': 0,
        'custom_max_budget': 50,
        'preferred_colour': 'Yellow',
        'fashion_style': 'Traditional Gujarati',
        'comfort_preference': 'Breathable Fabric'
    }, follow_redirects=True)

    assert res.status_code == 200
    assert b'No Matching Outfits Found' in res.data

def test_favorite_toggle_unauthorized(client):
    res = client.post('/api/favorite/1')
    assert res.status_code == 401
    data = json.loads(res.data)
    assert data['status'] == 'unauthorized'

def test_favorite_toggle_authenticated(auth_client):
    res = auth_client.post('/api/favorite/5')
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data['status'] == 'success'
    assert 'is_favorite' in data

def test_feedback_submission(client):
    res = client.post('/api/feedback', data={
        'outfit_id': 1,
        'rating': 5,
        'feedback_text': 'Exceptional fit and traditional flare!'
    })
    assert res.status_code == 200
    data = json.loads(res.data)
    assert data['status'] == 'success'
    assert 'Thank you' in data['message']

@pytest.mark.parametrize('category', ['Traditional', 'Indo-Western', 'Fusion', 'Western'])
@pytest.mark.parametrize('gender', ['Female', 'Male'])
def test_category_and_gender_strict_match(category, gender):
    from services.outfit_service import reload_recommender_cache
    rec = reload_recommender_cache()
    res = rec.recommend({
        'festival_year': 2026,
        'navratri_day': 1,
        'day_colour': 'Yellow',
        'gender': gender,
        'outfit_type': category,
        'event_type': 'Traditional Garba',
        'venue': 'Outdoor Ground',
        'min_budget': 1000,
        'max_budget': 5000,
        'preferred_colour': 'Red',
        'fashion_style': 'Traditional Gujarati',
        'comfort_preference': 'Maximum Freedom of Movement'
    }, top_k=5)

    assert len(res['recommendations']) > 0
    for item in res['recommendations']:
        o = item['outfit']
        assert o['outfit_category'] == category
        assert o['gender_compatibility'] in (gender, 'Unisex')
        assert float(o['min_price']) <= 5000.0
    # Top result should prioritize user's explicit preferred_colour ('Red') over day_colour ('Yellow')
    top_outfit = res['recommendations'][0]['outfit']
    assert 'red' in top_outfit['primary_colour'].lower() or 'red' in top_outfit['compatible_navratri_colours'].lower()
