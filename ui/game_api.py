import os
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS

from engine import Core

app = Flask(__name__, static_folder='ui')
CORS(app)

core = Core()


def run():
    app.run(debug=True, host='0.0.0.0')

@app.route('/')
def serve_frontend():
    index_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
    print(f"Serving index from: {index_path}")
    return send_file(index_path)

@app.route('/<path:path>')
def serve_static(path):
    static_path = os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__))), path)
    if os.path.exists(static_path):
        return send_file(static_path)
    else:
        return "Not Found", 404

@app.route('/api/game/state', methods=['GET'])
def get_state():
    state = {
        "snake": core.snake,
        "food": core.food,
        "direction": core.direction,
        "score": core.score,
        "game_over": core.game_over,
        "board_size": core.board_size
    }
    return jsonify(state)

@app.route('/api/game/direction', methods=['POST'])
def change_direction():
    if core.game_over:
        return jsonify({"message": "Game is over"}), 400

    data = request.get_json()
    direction = data["direction"]

    if not direction or direction not in ["up", "down", "left", "right"]:
        return jsonify({"error": "Invalid direction"}), 400

    core.change_direction(direction)

    return get_state()

@app.route('/api/game/move', methods=['POST'])
def move():
    if core.game_over:
        return jsonify({"message": "Game is over"}), 400

    core.move_snake()

    return get_state()


@app.route('/api/game/new', methods=['POST'])
def new_game():
    data = request.get_json()
    core.name = data["name"]
    core.board_size = data["board_size"]
    core.new_game()
    print("New game started!")
    return get_state()
