from flask import Blueprint, jsonify

ai_integration_bp = Blueprint('ai_integration', __name__, url_prefix='/ai-integration')

@ai_integration_bp.route('/', methods=['GET'])
def index():
    return jsonify({"message": "This is the AI integration service!"})
