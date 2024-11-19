from flask import Blueprint, jsonify

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/', methods=['GET'])
def index():
    return jsonify({"message": "This is the auth service!"})
