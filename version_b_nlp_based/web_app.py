import os
import secrets
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request, session

from chatbot_nlp import NLPChatbot

MAX_MESSAGE_LENGTH = 500
SESSION_MESSAGES = {}
BOT = None
BOT_LOAD_ERROR = None


def _init_bot():
    global BOT, BOT_LOAD_ERROR

    base_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(base_dir, 'chatbot_model.pkl')
    intent_map_path = os.path.join(base_dir, 'intent_map.pkl')

    try:
        BOT = NLPChatbot(model_path=model_path, intent_map_path=intent_map_path, fail_fast=False)
        BOT_LOAD_ERROR = None
    except Exception as exc:
        BOT = None
        BOT_LOAD_ERROR = str(exc)


def _now_iso():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')


def _get_session_id():
    session_id = session.get('chat_session_id')
    if not session_id:
        session_id = str(uuid.uuid4())
        session['chat_session_id'] = session_id

    if session_id not in SESSION_MESSAGES:
        SESSION_MESSAGES[session_id] = []

    return session_id


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config['SECRET_KEY'] = os.getenv('CHATBOT_SECRET_KEY', secrets.token_hex(32))
    app.config['MAX_MESSAGE_LENGTH'] = MAX_MESSAGE_LENGTH
    app.config['JSON_SORT_KEYS'] = False

    _init_bot()

    @app.get('/')
    def index():
        return render_template('index.html')

    @app.get('/api/health')
    def health():
        payload = {'status': 'ok', 'model_loaded': BOT is not None}
        if BOT is None:
            payload['error'] = BOT_LOAD_ERROR
        return jsonify(payload), 200

    @app.post('/api/chat')
    def chat():
        if BOT is None:
            return jsonify({'error': BOT_LOAD_ERROR or 'Model is not loaded. Run train_model.py first.'}), 503

        data = request.get_json(silent=True) or {}
        message = data.get('message', '')

        if not isinstance(message, str):
            return jsonify({'error': 'message must be a string'}), 400

        cleaned_message = message.strip()
        if not cleaned_message:
            return jsonify({'error': 'message must not be empty'}), 400

        if len(cleaned_message) > app.config['MAX_MESSAGE_LENGTH']:
            return jsonify({'error': f"message must be <= {app.config['MAX_MESSAGE_LENGTH']} characters"}), 400

        session_id = _get_session_id()

        payload = BOT.generate_response_payload(cleaned_message, log_to_file=True)
        timestamp = _now_iso()

        SESSION_MESSAGES[session_id].append(
            {'role': 'user', 'message': cleaned_message, 'timestamp': timestamp}
        )
        SESSION_MESSAGES[session_id].append(
            {
                'role': 'bot',
                'message': payload['reply'],
                'timestamp': timestamp,
                'intent': payload['intent'],
                'confidence': payload['confidence'],
            }
        )

        return (
            jsonify(
                {
                    'reply': payload['reply'],
                    'timestamp': timestamp,
                    'session_message_count': len(SESSION_MESSAGES[session_id]),
                }
            ),
            200,
        )

    @app.post('/api/reset')
    def reset_session():
        session_id = _get_session_id()
        SESSION_MESSAGES[session_id] = []
        return jsonify({'status': 'cleared'}), 200

    @app.errorhandler(404)
    def handle_404(_exc):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Not found'}), 404
        return 'Not found', 404

    @app.errorhandler(Exception)
    def handle_exception(exc):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal server error', 'detail': str(exc)}), 500
        return 'Internal server error', 500

    return app


app = create_app()


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
