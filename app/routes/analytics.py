from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user

from app.services.ai_service import get_analytics_payload

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/charts')
@login_required
def charts():
    payload = get_analytics_payload(current_user.id)
    return render_template('charts.html', user=current_user, analytics=payload)


@analytics_bp.route('/api/analytics')
@login_required
def api_analytics():
    return jsonify(get_analytics_payload(current_user.id))
