"""
Administrative Dashboard and Catalog Management Routes.
Protected by admin_required decorator and password hashing.
"""
import os
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from routes.auth import admin_required
from services.db import query_all, query_one, execute_insert, execute_update
from services.outfit_service import (
    get_all_outfits, get_outfit_by_id, create_outfit, update_outfit,
    toggle_outfit_availability, delete_outfit, update_outfit_image, reload_recommender_cache
)
from services.calendar_service import (
    get_available_years, get_calendar_for_year, update_or_create_day_color
)
from services.recommendation_service import (
    get_recommendation_weights, update_recommendation_weights, get_all_feedback
)
from ml.train_model import train_and_persist
from ml.evaluate_model import run_evaluation

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        admin = query_one("SELECT * FROM admins WHERE username = %s OR email = %s", (username, username.lower()))
        if admin and check_password_hash(admin['password_hash'], password):
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            session['admin_name'] = admin['full_name']
            flash(f"Welcome to Admin Portal, {admin['full_name']}!", 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash("Invalid administrator credentials.", "danger")

    return render_template('admin/login.html')

@admin_bp.route('/logout')
def logout():
    session.pop('admin_id', None)
    session.pop('admin_username', None)
    session.pop('admin_name', None)
    flash("Administrator session closed.", "info")
    return redirect(url_for('admin.login'))

@admin_bp.route('/')
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    # Metrics
    total_outfits = query_one("SELECT COUNT(*) as cnt FROM outfits")['cnt']
    total_users = query_one("SELECT COUNT(*) as cnt FROM users")['cnt']
    total_recs = query_one("SELECT COUNT(*) as cnt FROM outfit_recommendations")['cnt']
    
    avg_rating_res = query_one("SELECT AVG(rating) as avg_r, COUNT(*) as cnt FROM user_feedback")
    avg_rating = round(avg_rating_res['avg_r'], 2) if avg_rating_res['avg_r'] else 4.8
    total_feedback = avg_rating_res['cnt']

    # Popular categories breakdown
    cat_counts = query_all("SELECT outfit_category, COUNT(*) as cnt FROM outfits GROUP BY outfit_category")
    
    # Color distribution
    color_counts = query_all("SELECT primary_colour, COUNT(*) as cnt FROM outfits GROUP BY primary_colour ORDER BY cnt DESC LIMIT 7")

    recent_feedback = get_all_feedback(limit=6)

    # Active model version
    active_model = query_one("SELECT * FROM model_versions WHERE is_active = 1 ORDER BY id DESC LIMIT 1")

    stats = {
        'total_outfits': total_outfits,
        'total_users': total_users,
        'total_recommendations': total_recs,
        'avg_rating': avg_rating,
        'total_feedback': total_feedback
    }

    return render_template(
        'admin/admin_dashboard.html',
        stats=stats,
        cat_counts=cat_counts,
        color_counts=color_counts,
        recent_feedback=recent_feedback,
        active_model=active_model
    )

@admin_bp.route('/outfits')
@admin_required
def outfits():
    category = request.args.get('category')
    gender = request.args.get('gender')
    search = request.args.get('search')
    outfit_list = get_all_outfits(category=category, gender=gender, search=search, limit=300)
    return render_template('admin/manage_outfits.html', outfits=outfit_list)

@admin_bp.route('/outfits/create', methods=['POST'])
@admin_required
def outfit_create():
    try:
        data = request.form.to_dict()
        
        # Handle optional image upload
        image_path = 'images/placeholders/default_outfit.svg'
        if 'image_file' in request.files:
            file = request.files['image_file']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                allowed = current_app.config['ALLOWED_EXTENSIONS']
                if '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed:
                    save_name = f"custom_{int(os.times()[4] * 1000)}_{filename}"
                    dest = os.path.join(current_app.config['UPLOAD_FOLDER'], save_name)
                    file.save(dest)
                    image_path = f"images/outfits/{save_name}"

        data['image_path'] = image_path
        new_id = create_outfit(data)
        flash(f"Outfit #{new_id} successfully added to catalog.", "success")
    except Exception as e:
        flash(f"Error adding outfit: {str(e)}", "danger")

    return redirect(url_for('admin.outfits'))

@admin_bp.route('/outfits/edit/<int:outfit_id>', methods=['POST'])
@admin_required
def outfit_edit(outfit_id):
    try:
        data = request.form.to_dict()
        update_outfit(outfit_id, data)
        
        # Handle image replacement if provided
        if 'image_file' in request.files:
            file = request.files['image_file']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                allowed = current_app.config['ALLOWED_EXTENSIONS']
                if '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed:
                    save_name = f"custom_{outfit_id}_{filename}"
                    dest = os.path.join(current_app.config['UPLOAD_FOLDER'], save_name)
                    file.save(dest)
                    update_outfit_image(outfit_id, f"images/outfits/{save_name}")

        flash(f"Outfit #{outfit_id} updated successfully.", "success")
    except Exception as e:
        flash(f"Error updating outfit: {str(e)}", "danger")

    return redirect(url_for('admin.outfits'))

@admin_bp.route('/outfits/toggle/<int:outfit_id>', methods=['POST'])
@admin_required
def outfit_toggle(outfit_id):
    status = toggle_outfit_availability(outfit_id)
    msg = "activated" if status == 1 else "deactivated"
    flash(f"Outfit #{outfit_id} catalog status set to {msg}.", "info")
    return redirect(url_for('admin.outfits'))

@admin_bp.route('/outfits/delete/<int:outfit_id>', methods=['POST'])
@admin_required
def outfit_delete(outfit_id):
    delete_outfit(outfit_id)
    flash(f"Outfit #{outfit_id} removed from catalog.", "success")
    return redirect(url_for('admin.outfits'))

@admin_bp.route('/calendar', methods=['GET', 'POST'])
@admin_required
def calendar():
    years = get_available_years()
    selected_year = int(request.args.get('year', years[0] if years else 2026))

    if request.method == 'POST':
        # Update day color entry
        day = int(request.form.get('navratri_day'))
        color_name = request.form.get('colour_name', '').strip()
        color_hex = request.form.get('colour_hex', '').strip()
        description = request.form.get('description', '').strip()
        source = request.form.get('source_reference', 'Admin Configuration').strip()

        update_or_create_day_color(selected_year, day, color_name, color_hex, description, source)
        flash(f"Day {day} color settings for {selected_year} saved.", "success")
        return redirect(url_for('admin.calendar', year=selected_year))

    days = get_calendar_for_year(selected_year)
    return render_template('admin/manage_calendar.html', years=years, selected_year=selected_year, days=days)

@admin_bp.route('/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'save_weights':
            weights = {
                'color_weight': float(request.form.get('color_weight', 0.25)),
                'outfit_type_weight': float(request.form.get('outfit_type_weight', 0.20)),
                'budget_weight': float(request.form.get('budget_weight', 0.20)),
                'event_venue_weight': float(request.form.get('event_venue_weight', 0.15)),
                'fashion_style_weight': float(request.form.get('fashion_style_weight', 0.10)),
                'comfort_fabric_weight': float(request.form.get('comfort_fabric_weight', 0.10))
            }
            update_recommendation_weights(weights)
            flash("Recommendation scoring weights updated successfully.", "success")
            
        elif action == 'retrain_model':
            try:
                train_and_persist()
                eval_metrics = run_evaluation()
                reload_recommender_cache()
                flash(
                    f"ML feature vectors retrained! Benchmark evaluation: Precision@5 = {eval_metrics['precision_at_5']:.4f}, "
                    f"NDCG@5 = {eval_metrics['ndcg_at_5']:.4f}, MRR = {eval_metrics['mrr']:.4f}.",
                    "success"
                )
            except Exception as e:
                flash(f"Model retraining failed: {str(e)}", "danger")

        return redirect(url_for('admin.settings'))

    weights = get_recommendation_weights()
    
    # Load model metadata JSON
    meta_path = os.path.join(current_app.root_path, 'ml', 'model_metadata.json')
    model_meta = {}
    if os.path.exists(meta_path):
        with open(meta_path, 'r', encoding='utf-8') as f:
            model_meta = json.load(f)

    # Active model row from DB
    db_model = query_one("SELECT * FROM model_versions WHERE is_active = 1 ORDER BY id DESC LIMIT 1")

    return render_template(
        'admin/manage_settings.html',
        weights=weights,
        model_meta=model_meta,
        db_model=db_model
    )
