from flask import Blueprint, jsonify

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@analytics_bp.route('/', methods=['GET'])
def index():
    return jsonify({"message": "This is the analytics service!"})
