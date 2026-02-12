import os
import pickle
import random
from datetime import datetime

import numpy as np


class NLPChatbot:
    """
    An NLP-based customer service chatbot using machine learning for intent classification.
    Uses TF-IDF + Naive Bayes for smarter intent recognition.
    """

    def __init__(self, model_path='chatbot_model.pkl', intent_map_path='intent_map.pkl', fail_fast=True):
        """
        Initialize the NLP chatbot by loading trained model and intent map.

        Args:
            model_path (str): Path to the trained model pickle file
            intent_map_path (str): Path to the intent-response mapping pickle file
            fail_fast (bool): Exit process when files are missing (CLI default behavior)
        """
        try:
            self.model = self.load_model(model_path)
            self.intent_map = self.load_intent_map(intent_map_path)
        except FileNotFoundError as exc:
            if fail_fast:
                print(f"Error: {exc}")
                raise SystemExit(1) from exc
            raise

        self.confidence_threshold = 0.3  # Minimum confidence for predictions
        print('NLP Chatbot initialized successfully!')

    def load_model(self, model_path):
        """
        Load the trained model from disk.

        Args:
            model_path (str): Path to model file

        Returns:
            Pipeline: Trained model pipeline
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model file not found: {model_path}. Run train_model.py first to create chatbot_model.pkl."
            )

        with open(model_path, 'rb') as file:
            model = pickle.load(file)
        return model

    def load_intent_map(self, intent_map_path):
        """
        Load the intent-to-response mapping from disk.

        Args:
            intent_map_path (str): Path to intent map file

        Returns:
            dict: Intent-response mapping
        """
        if not os.path.exists(intent_map_path):
            raise FileNotFoundError(
                f"Intent map file not found: {intent_map_path}. Run train_model.py first to create intent_map.pkl."
            )

        with open(intent_map_path, 'rb') as file:
            intent_map = pickle.load(file)
        return intent_map

    def preprocess_input(self, user_input):
        """
        Clean and normalize user input.

        Args:
            user_input (str): Raw user input

        Returns:
            str: Cleaned input
        """
        return user_input.lower().strip()

    def predict_intent(self, user_input):
        """
        Predict the intent of user input using the trained model.

        Args:
            user_input (str): User's message

        Returns:
            tuple: (predicted_intent, confidence_score)
        """
        processed_input = self.preprocess_input(user_input)

        predicted_intent = self.model.predict([processed_input])[0]

        confidence_scores = self.model.predict_proba([processed_input])[0]
        max_confidence = np.max(confidence_scores)

        return predicted_intent, max_confidence

    def generate_response_payload(self, user_input, log_to_file=True):
        """
        Predict intent and prepare response data for CLI or web interfaces.

        Args:
            user_input (str): User input message
            log_to_file (bool): Whether to append interaction to log file

        Returns:
            dict: reply, intent, confidence, used_fallback
        """
        if not user_input or not user_input.strip():
            return {
                'reply': "I didn't catch that. Could you please say something?",
                'intent': None,
                'confidence': 0.0,
                'used_fallback': False,
            }

        intent, confidence = self.predict_intent(user_input)

        used_fallback = confidence < self.confidence_threshold or intent not in self.intent_map
        if used_fallback:
            reply = self.fallback_response()
        else:
            reply = random.choice(self.intent_map[intent])

        if log_to_file:
            self.log_conversation(user_input, reply, intent, confidence)

        return {
            'reply': reply,
            'intent': intent,
            'confidence': float(confidence),
            'used_fallback': used_fallback,
        }

    def get_response(self, user_input):
        """
        Generate a response based on predicted intent.

        Args:
            user_input (str): User's message

        Returns:
            str: Bot's response
        """
        payload = self.generate_response_payload(user_input, log_to_file=False)
        return payload['reply']

    def fallback_response(self):
        """
        Provide fallback response when confidence is low or intent unknown.

        Returns:
            str: Fallback message
        """
        fallback_messages = [
            "I'm not quite sure what you mean. Could you rephrase that?",
            "I didn't fully understand that. Can you ask in a different way?",
            "Sorry, I'm not certain about that. Try asking about orders, returns, shipping, or payments.",
            "Hmm, I'm not confident about my answer. Could you clarify or ask about order tracking, refunds, or contact info?",
            "I'm still learning! You can ask me about order status, returns, payment methods, or working hours.",
        ]
        return random.choice(fallback_messages)

    def log_conversation(self, user_input, bot_response, intent=None, confidence=None):
        """
        Log conversation with metadata for analysis.

        Args:
            user_input (str): User's message
            bot_response (str): Bot's response
            intent (str): Predicted intent
            confidence (float): Prediction confidence
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        confidence_text = f'{confidence:.2f}' if confidence is not None else 'N/A'
        log_entry = (
            f"[{timestamp}] User: {user_input} | Intent: {intent} "
            f"| Confidence: {confidence_text} | Bot: {bot_response}\n"
        )

        try:
            with open('conversation_log_nlp.txt', 'a', encoding='utf-8') as log_file:
                log_file.write(log_entry)
        except Exception as exc:
            print(f'Warning: Could not log conversation: {exc}')

    def run(self):
        """
        Main conversation loop for the chatbot.
        """
        print('\n' + '=' * 60)
        print('   Welcome to ShopEase AI Customer Service!')
        print('   Powered by NLP Intent Classification')
        print('=' * 60)
        print('I can intelligently help you with:')
        print('   - Order tracking and status')
        print('   - Returns and refunds')
        print('   - Payment methods')
        print('   - Shipping information')
        print('   - Contact details and working hours')
        print("\nType 'quit', 'exit', or 'bye' to end the conversation.")
        print('=' * 60 + '\n')

        while True:
            user_input = input('You: ').strip()

            if user_input.lower() in ['quit', 'exit']:
                print('\nBot: Thank you for contacting ShopEase! Have a wonderful day!\n')
                break

            payload = self.generate_response_payload(user_input, log_to_file=True)
            response = payload['reply']
            intent = payload['intent']
            confidence = payload['confidence']

            print(f'\nBot: {response}\n')

            if intent == 'goodbye' and confidence > self.confidence_threshold:
                break


def main():
    """
    Entry point for the NLP chatbot application.
    """
    chatbot = NLPChatbot(
        model_path='chatbot_model.pkl',
        intent_map_path='intent_map.pkl',
    )
    chatbot.run()


if __name__ == '__main__':
    main()
