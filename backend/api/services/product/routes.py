from flask import Blueprint, jsonify

product_bp = Blueprint('product', __name__, url_prefix='/product')

@product_bp.route('/', methods=['GET'])
def index():
    return jsonify({"message": "This is the product service!"})
