from flask import Blueprint, jsonify

invitation_bp = Blueprint('invitation', __name__, url_prefix='/invitation')

@invitation_bp.route('/', methods=['GET'])
def index():
    return jsonify({"message": "This is the invitation service!"})
