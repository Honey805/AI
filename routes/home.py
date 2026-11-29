"""
Public Homepage and Informational Routes for Navratri AI Stylist.
"""
from flask import Blueprint, render_template
from services.outfit_service import get_featured_outfits
from services.calendar_service import get_calendar_for_year

home_bp = Blueprint('home', __name__)

@home_bp.route('/')
def index():
    featured_outfits = get_featured_outfits(limit=6)
    calendar_preview = get_calendar_for_year(2026)
    return render_template('index.html', outfits=featured_outfits, calendar=calendar_preview)

@home_bp.route('/about')
def about():
    return render_template('about.html')
