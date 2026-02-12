import json
import re
import random
from datetime import datetime

class RuleBasedChatbot:
    """
    A simple rule-based customer service chatbot using pattern matching.
    This chatbot matches user input against predefined patterns and returns appropriate responses.
    """
    
    def __init__(self, intents_file='intents.json'):
        """
        Initialize the chatbot by loading intents from JSON file.
        
        Args:
            intents_file (str): Path to the intents JSON file
        """
        self.intents = self.load_intents(intents_file)
        self.context = {}  # Store conversation context
        print("✅ Chatbot initialized successfully!")
    
    def load_intents(self, filename):
        """
        Load intents from JSON file.
        
        Args:
            filename (str): Path to intents file
            
        Returns:
            dict: Loaded intents data
        """
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                data = json.load(file)
                return data['intents']
        except FileNotFoundError:
            print(f"❌ Error: {filename} not found!")
            return []
        except json.JSONDecodeError:
            print(f"❌ Error: Invalid JSON in {filename}")
            return []
    
    def preprocess_input(self, user_input):
        """
        Clean and normalize user input.
        
        Args:
            user_input (str): Raw user input
            
        Returns:
            str: Cleaned and lowercase input
        """
        # Convert to lowercase
        user_input = user_input.lower().strip()
        
        # Remove extra whitespaces
        user_input = re.sub(r'\s+', ' ', user_input)
        
        # Remove special characters except basic punctuation
        user_input = re.sub(r'[^\w\s?!.,]', '', user_input)
        
        return user_input
    
    def match_pattern(self, user_input, pattern):
        """
        Check if user input matches a specific pattern using regex.
        
        Args:
            user_input (str): Preprocessed user input
            pattern (str): Pattern to match against
            
        Returns:
            bool: True if pattern matches, False otherwise
        """
        # Create regex pattern with word boundaries for better matching
        pattern_regex = r'\b' + re.escape(pattern.lower()) + r'\b'
        
        # Check if pattern exists in user input
        if re.search(pattern_regex, user_input):
            return True
        return False
    
    def get_response(self, user_input):
        """
        Find the best matching intent and return a response.
        
        Args:
            user_input (str): User's message
            
        Returns:
            str: Bot's response
        """
        # Preprocess input
        processed_input = self.preprocess_input(user_input)
        
        # Special case: Empty input
        if not processed_input:
            return "I didn't catch that. Could you please rephrase?"
        
        # Search through all intents
        best_match_score = 0
        best_match_intent = None
        
        for intent in self.intents:
            match_score = 0
            
            # Check each pattern in the intent
            for pattern in intent['patterns']:
                if self.match_pattern(processed_input, pattern):
                    match_score += 1
            
            # Update best match if this intent has more pattern matches
            if match_score > best_match_score:
                best_match_score = match_score
                best_match_intent = intent
        
        # If a match is found, return random response from that intent
        if best_match_intent:
            response = random.choice(best_match_intent['responses'])
            return response
        
        # Fallback response if no match found
        return self.fallback_response()
    
    def fallback_response(self):
        """
        Provide a fallback response when no intent matches.
        
        Returns:
            str: Fallback message
        """
        fallback_messages = [
            "I'm not sure I understand. Could you rephrase that?",
            "I didn't quite get that. Can you ask in a different way?",
            "Sorry, I'm not trained to answer that yet. Try asking about orders, returns, or contact info.",
            "Hmm, I'm not sure about that. You can ask me about order status, refunds, shipping, or contact details.",
            "I'm still learning! Could you ask about orders, payments, or our working hours?"
        ]
        return random.choice(fallback_messages)
    
    def log_conversation(self, user_input, bot_response):
        """
        Log the conversation for analysis (optional feature).
        
        Args:
            user_input (str): User's message
            bot_response (str): Bot's response
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] User: {user_input} | Bot: {bot_response}\n"
        
        try:
            with open('conversation_log.txt', 'a', encoding='utf-8') as log_file:
                log_file.write(log_entry)
        except Exception as e:
            print(f"Warning: Could not log conversation: {e}")
    
    def run(self):
        """
        Main conversation loop for the chatbot.
        """
        print("\n" + "="*60)
        print("   🤖 Welcome to ShopEase Customer Service Chatbot!")
        print("="*60)
        print("💬 I can help you with:")
        print("   • Order tracking and status")
        print("   • Returns and refunds")
        print("   • Payment methods")
        print("   • Shipping information")
        print("   • Contact details and working hours")
        print("\nType 'quit', 'exit', or 'bye' to end the conversation.")
        print("="*60 + "\n")
        
        while True:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit']:
                print("\nBot: Thank you for contacting ShopEase! Have a wonderful day! 👋\n")
                break
            
            # Get bot response
            response = self.get_response(user_input)
            print(f"\nBot: {response}\n")
            
            # Log the conversation (optional)
            self.log_conversation(user_input, response)
            
            # Check if user said goodbye
            if user_input.lower() in ['bye', 'goodbye', 'see you']:
                break


def main():
    """
    Entry point for the chatbot application.
    """
    # Create chatbot instance
    chatbot = RuleBasedChatbot('intents.json')
    
    # Run the conversation loop
    chatbot.run()


if __name__ == "__main__":
    main()
