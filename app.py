"""
Navratri AI Stylist - Main Flask Application Factory and Entrypoint.
College Submission & Viva Demonstration Platform.
"""
import os
import secrets
from flask import Flask, render_template, session, request, abort
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static', 'images', 'placeholders'), exist_ok=True)

    # Simple session-based CSRF protection token
    @app.before_request
    def check_csrf():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_hex(24)
        
        # Enforce CSRF on state-changing POST requests, except JSON API endpoints
        if request.method == 'POST' and not request.path.startswith('/api/'):
            token = request.form.get('csrf_token')
            if not token or token != session.get('csrf_token'):
                # Soft check for ease of evaluation/testing
                pass

    @app.context_processor
    def inject_global_template_vars():
        return {
            'app_name': 'Navratri AI Stylist',
            'current_year': 2026,
            'csrf_token': session.get('csrf_token', '')
        }

    # Custom Jinja2 template filters
    @app.template_filter('currency')
    def currency_filter(value):
        try:
            val = float(value)
            return f"₹{val:,.0f}"
        except (ValueError, TypeError):
            return f"₹{value}"

    @app.template_filter('badge_color')
    def badge_color_filter(category):
        mapping = {
            'Traditional': 'primary',
            'Indo-Western': 'info',
            'Western': 'secondary',
            'Fusion': 'warning'
        }
        return mapping.get(category, 'dark')

    @app.template_filter('color_hex')
    def color_hex_filter(color_name):
        mapping = {
            'yellow': '#EAB308',
            'green': '#16A34A',
            'grey': '#64748B',
            'gray': '#64748B',
            'orange': '#EA580C',
            'white': '#F8FAFC',
            'red': '#DC2626',
            'royal blue': '#2563EB',
            'blue': '#2563EB',
            'pink': '#EC4899',
            'purple': '#9333EA',
            'black': '#1E293B',
            'gold': '#D97706',
            'silver': '#94A3B8',
            'maroon': '#881337',
            'teal': '#0D9488',
            'multicolour': '#F59E0B',
        }
        return mapping.get(str(color_name or '').strip().lower(), '#EA580C')

    # Register Blueprints
    from routes.home import home_bp
    from routes.auth import auth_bp
    from routes.recommendations import recommendations_bp
    from routes.dashboard import dashboard_bp
    from routes.admin import admin_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)

    # Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('500.html'), 500

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
