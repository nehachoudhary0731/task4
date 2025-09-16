from flask import Flask, request, jsonify

app = Flask(__name__)
users = {}
user_id_counter = 1

def validate_user_data(data, require_all_fields=False):
    """Helper function to validate user data"""
    errors = []
    
    if require_all_fields:
        if 'name' not in data or not data['name'].strip():
            errors.append("Name is required")
        if 'email' not in data or not data['email'].strip():
            errors.append("Email is required")
    else:
        if 'name' in data and not data['name'].strip():
            errors.append("Name cannot be empty")
        if 'email' in data and not data['email'].strip():
            errors.append("Email cannot be empty")
    
    if 'email' in data and data['email']:
        if '@' not in data['email']:
            errors.append("Invalid email format")
    
    if 'age' in data and data['age'] is not None:
        try:
            age = int(data['age'])
            if age < 0 or age > 150:
                errors.append("Age must be between 0 and 150")
        except ValueError:
            errors.append("Age must be a number")
    
    return errors

@app.route('/')
def index():
    """Root endpoint with API information"""
    return jsonify({
        "message": "User Management API",
        "version": "1.0",
        "endpoints": {
            "GET /users": "Get all users",
            "GET /users/<id>": "Get a specific user",
            "POST /users": "Create a new user",
            "PUT /users/<id>": "Update a user",
            "DELETE /users/<id>": "Delete a user"
        }
    }), 200

@app.route('/users', methods=['GET'])
def get_users():
    """Get all users"""
    return jsonify(list(users.values())), 200

@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user by ID"""
    user = users.get(user_id)
    if user:
        return jsonify(user), 200
    return jsonify({"error": f"User with ID {user_id} not found"}), 404

@app.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    global user_id_counter
    
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    data = request.get_json()
    
    validation_errors = validate_user_data(data, require_all_fields=True)
    if validation_errors:
        return jsonify({"errors": validation_errors}), 400
    
    for user in users.values():
        if user['email'] == data['email']:
            return jsonify({"error": "Email already exists"}), 409
    
    user_id = user_id_counter
    user_id_counter += 1
    
    user = {
        'id': user_id,
        'name': data['name'].strip(),
        'email': data['email'].strip()
    }
    
    if 'age' in data and data['age'] is not None:
        user['age'] = int(data['age'])
    
    users[user_id] = user
    return jsonify(user), 201

@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update an existing user"""
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    
    if user_id not in users:
        return jsonify({"error": f"User with ID {user_id} not found"}), 404
    
    data = request.get_json()

    validation_errors = validate_user_data(data)
    if validation_errors:
        return jsonify({"errors": validation_errors}), 400
    
    if 'email' in data:
        for uid, user in users.items():
            if uid != user_id and user['email'] == data['email'].strip():
                return jsonify({"error": "Email already exists"}), 409
    
    if 'name' in data:
        users[user_id]['name'] = data['name'].strip()
    if 'email' in data:
        users[user_id]['email'] = data['email'].strip()
    if 'age' in data:
        users[user_id]['age'] = int(data['age']) if data['age'] is not None else None
    
    return jsonify(users[user_id]), 200

@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    if user_id not in users:
        return jsonify({"error": f"User with ID {user_id} not found"}), 404
    
    del users[user_id]
    return jsonify({"message": "User deleted successfully"}), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)