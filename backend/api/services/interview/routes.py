from flask import Blueprint, jsonify

interview_bp = Blueprint('interview', __name__, url_prefix='/interview')

@interview_bp.route('/', methods=['GET'])
def index():
    return jsonify({"message": "This is the interview service!"})
