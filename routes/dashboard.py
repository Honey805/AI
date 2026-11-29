"""
User Dashboard and History Routes for Navratri AI Stylist.
"""
from flask import Blueprint, render_template, session
from routes.auth import login_required
from services.recommendation_service import (
    get_user_recommendations, get_user_favorites, get_feedback_for_user
)

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    user_id = session['user_id']
    recent_recs = get_user_recommendations(user_id, limit=5)
    favorites = get_user_favorites(user_id)
    feedbacks = get_feedback_for_user(user_id)
    
    stats = {
        'total_recommendations': len(recent_recs),
        'total_favorites': len(favorites),
        'total_feedback': len(feedbacks)
    }
    
    return render_template(
        'dashboard.html',
        recent_recs=recent_recs,
        favorites=favorites[:4],
        feedbacks=feedbacks[:5],
        stats=stats
    )

@dashboard_bp.route('/dashboard/favorites')
@login_required
def favorites():
    user_id = session['user_id']
    all_favorites = get_user_favorites(user_id)
    return render_template('favorites.html', favorites=all_favorites)

@dashboard_bp.route('/dashboard/history')
@login_required
def history():
    user_id = session['user_id']
    all_history = get_user_recommendations(user_id, limit=50)
    return render_template('history.html', history=all_history)
