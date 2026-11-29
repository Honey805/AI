"""
Recommendation and Outfit Catalog Routes for Navratri AI Stylist.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from services.calendar_service import get_available_years, get_day_color
from services.outfit_service import get_outfit_by_id, get_similar_outfits
from services.recommendation_service import (
    generate_and_save_recommendations, get_recommendation_by_id,
    toggle_favorite, is_favorite, add_user_feedback
)
from ml.recommend import parse_accessories

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/recommend', methods=['GET', 'POST'])
def recommend():
    if request.method == 'GET':
        years = get_available_years()
        # Default Day 1 color for year 2026
        initial_day_color = get_day_color(2026, 1)
        preselected_category = request.args.get('category', 'Traditional')
        if preselected_category not in ('Traditional', 'Indo-Western', 'Fusion', 'Western'):
            preselected_category = 'Traditional'
        return render_template(
            'recommendation_form.html',
            years=years,
            initial_color=initial_day_color,
            preselected_category=preselected_category
        )

    # Process POST form submission
    try:
        festival_year = int(request.form.get('festival_year', 2026))
        navratri_day = int(request.form.get('navratri_day', 1))
        gender = request.form.get('gender', 'Unisex')
        outfit_type = request.form.get('outfit_type', 'Traditional')
        event_type = request.form.get('event_type', 'Traditional Garba')
        venue = request.form.get('venue', 'Outdoor Ground')
        
        # Budget handling
        budget_tier = request.form.get('budget_tier', '₹1,000–₹2,000')
        min_budget = request.form.get('custom_min_budget')
        max_budget = request.form.get('custom_max_budget')
        
        # If custom budgets not filled, use tier mapping
        tier_map = {
            'Under ₹500': (0.0, 500.0),
            '₹500–₹1,000': (500.0, 1000.0),
            '₹1,000–₹2,000': (1000.0, 2000.0),
            '₹2,000–₹3,000': (2000.0, 3000.0),
            '₹3,000–₹5,000': (3000.0, 5000.0),
            'Above ₹5,000': (5000.0, 10000.0)
        }
        
        if min_budget is None or min_budget == '' or max_budget is None or max_budget == '' or float(max_budget) <= 0:
            t_min, t_max = tier_map.get(budget_tier, (1000.0, 2000.0))
            min_b = t_min
            max_b = t_max
        else:
            min_b = max(0.0, float(min_budget))
            max_b = max(0.0, float(max_budget))
            if min_b > max_b:
                min_b = max_b

        preferred_colour = request.form.get('preferred_colour', 'Day Colour')
        custom_colour = request.form.get('custom_colour', '').strip()
        if preferred_colour == 'Custom' and custom_colour:
            preferred_colour = custom_colour

        fashion_style = request.form.get('fashion_style', 'Traditional Gujarati')
        comfort_preference = request.form.get('comfort_preference', 'Maximum Freedom of Movement')
        weather_preference = request.form.get('weather_preference', 'Normal Weather')

        # Additional optional preferences
        additional = {
            'preferred_fabric': request.form.get('preferred_fabric', ''),
            'sleeve_style': request.form.get('sleeve_style', ''),
            'outfit_fit': request.form.get('outfit_fit', ''),
            'footwear_preference': request.form.get('footwear_preference', ''),
            'embroidery_preference': request.form.get('embroidery_preference', ''),
            'style_notes': request.form.get('style_notes', '').strip()
        }

        user_prefs = {
            'festival_year': festival_year,
            'navratri_day': navratri_day,
            'gender': gender,
            'outfit_type': outfit_type,
            'event_type': event_type,
            'venue': venue,
            'budget_tier': budget_tier,
            'min_budget': min_b,
            'max_budget': max_b,
            'preferred_colour': preferred_colour,
            'fashion_style': fashion_style,
            'comfort_preference': comfort_preference,
            'weather_preference': weather_preference,
            'additional_preferences': additional
        }

        user_id = session.get('user_id')
        result = generate_and_save_recommendations(user_prefs, user_id=user_id)
        
        return redirect(url_for('recommendations.show_results', rec_id=result['recommendation_id']))

    except Exception as e:
        flash(f"Error analyzing preferences: {str(e)}", 'danger')
        return redirect(url_for('recommendations.recommend'))

@recommendations_bp.route('/recommendations/<int:rec_id>')
def show_results(rec_id):
    data = get_recommendation_by_id(rec_id)
    if not data:
        flash("Recommendation session not found.", "warning")
        return redirect(url_for('recommendations.recommend'))

    user_id = session.get('user_id')
    # Check favorite status for items
    for item in data['recommendations']:
        item['is_favorite'] = is_favorite(user_id, item['outfit']['id'])

    return render_template('results.html', session=data['session'], recommendations=data['recommendations'])

@recommendations_bp.route('/outfits/<int:outfit_id>')
def outfit_details(outfit_id):
    outfit = get_outfit_by_id(outfit_id)
    if not outfit:
        flash("Outfit not found in catalog.", "danger")
        return redirect(url_for('home.index'))

    user_id = session.get('user_id')
    outfit_fav = is_favorite(user_id, outfit_id)
    similar = get_similar_outfits(outfit_id, top_n=4)
    
    # Parse accessories list with consistent pricing
    accessories, total_acc_cost = parse_accessories(outfit.get('recommended_accessories', ''))
    bundle_total = round(float(outfit['max_price']) + total_acc_cost, 2)

    return render_template(
        'outfit_details.html',
        outfit=outfit,
        is_favorite=outfit_fav,
        similar_outfits=similar,
        accessories=accessories,
        accessory_cost=total_acc_cost,
        bundle_cost=bundle_total
    )

@recommendations_bp.route('/compare')
def compare():
    ids_str = request.args.get('ids', '')
    if not ids_str:
        flash("No outfits selected for comparison.", "warning")
        return redirect(url_for('recommendations.recommend'))

    try:
        outfit_ids = [int(i.strip()) for i in ids_str.split(',') if i.strip()]
        outfits = [get_outfit_by_id(oid) for oid in outfit_ids if get_outfit_by_id(oid)]
        return render_template('compare.html', outfits=outfits)
    except Exception as e:
        flash("Invalid comparison parameters.", "danger")
        return redirect(url_for('home.index'))

@recommendations_bp.route('/api/day-color/<int:year>/<int:day>')
def api_day_color(year, day):
    color_entry = get_day_color(year, day)
    return jsonify({
        'status': 'success',
        'year': year,
        'day': day,
        'colour_name': color_entry['colour_name'],
        'colour_hex': color_entry['colour_hex'],
        'description': color_entry['description']
    })

@recommendations_bp.route('/api/favorite/<int:outfit_id>', methods=['POST'])
def api_toggle_favorite(outfit_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'status': 'unauthorized', 'message': 'Please login to save favorite outfits.'}), 401
    
    is_fav = toggle_favorite(user_id, outfit_id)
    return jsonify({'status': 'success', 'is_favorite': is_fav, 'outfit_id': outfit_id})

@recommendations_bp.route('/api/feedback', methods=['POST'])
def api_submit_feedback():
    user_id = session.get('user_id')
    outfit_id = request.form.get('outfit_id')
    rec_id = request.form.get('recommendation_id')
    rating = request.form.get('rating', 5)
    feedback_text = request.form.get('feedback_text', '').strip()

    if not outfit_id:
        return jsonify({'status': 'error', 'message': 'Outfit ID is required.'}), 400

    feedback_id = add_user_feedback(user_id, int(outfit_id), int(rec_id) if rec_id else None, int(rating), feedback_text)
    return jsonify({
        'status': 'success',
        'message': 'Thank you! Your feedback helps evaluate and improve our recommendations.',
        'feedback_id': feedback_id
    })
