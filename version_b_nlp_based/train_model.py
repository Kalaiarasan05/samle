import json
import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import re

class ChatbotTrainer:
    """
    Train an intent classification model using TF-IDF and Naive Bayes.
    """
    
    def __init__(self, intents_file='intents.json'):
        """
        Initialize the trainer with intents data.
        
        Args:
            intents_file (str): Path to intents JSON file
        """
        self.intents_data = self.load_intents(intents_file)
        self.model = None
        self.intent_labels = []
        
    def load_intents(self, filename):
        """
        Load intents from JSON file.
        
        Args:
            filename (str): Path to intents file
            
        Returns:
            list: List of intent dictionaries
        """
        with open(filename, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data['intents']
    
    def prepare_training_data(self):
        """
        Prepare training data from intents.
        
        Returns:
            tuple: (training_texts, training_labels, intent_map)
        """
        training_texts = []
        training_labels = []
        intent_map = {}
        
        # Extract patterns and labels from intents
        for intent in self.intents_data:
            tag = intent['tag']
            intent_map[tag] = intent['responses']
            
            for pattern in intent['patterns']:
                training_texts.append(pattern.lower())
                training_labels.append(tag)
        
        self.intent_labels = list(set(training_labels))
        
        print(f"✅ Prepared {len(training_texts)} training samples")
        print(f"✅ Found {len(self.intent_labels)} unique intents")
        
        return training_texts, training_labels, intent_map
    
    def train(self):
        """
        Train the intent classification model.
        
        Returns:
            Pipeline: Trained model pipeline
        """
        print("\n🔄 Training chatbot model...")
        
        # Prepare data
        X_train, y_train, intent_map = self.prepare_training_data()
        
        # Create pipeline with TF-IDF vectorizer and Naive Bayes classifier
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(
                lowercase=True,
                max_features=500,
                ngram_range=(1, 2),  # Use unigrams and bigrams
                stop_words='english'
            )),
            ('classifier', MultinomialNB(alpha=0.1))
        ])
        
        # Train the model
        self.model.fit(X_train, y_train)
        
        print("✅ Model training completed!")
        
        return self.model, intent_map
    
    def save_model(self, model_path='chatbot_model.pkl', intent_map_path='intent_map.pkl'):
        """
        Save trained model and intent map to disk.
        
        Args:
            model_path (str): Path to save model
            intent_map_path (str): Path to save intent map
        """
        if self.model is None:
            print("❌ No model to save. Train the model first!")
            return
        
        # Save model
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"✅ Model saved to {model_path}")
        
        # Save intent map
        _, _, intent_map = self.prepare_training_data()
        with open(intent_map_path, 'wb') as f:
            pickle.dump(intent_map, f)
        print(f"✅ Intent map saved to {intent_map_path}")
    
    def evaluate_model(self):
        """
        Quick evaluation of model with sample predictions.
        """
        if self.model is None:
            print("❌ Train the model first!")
            return
        
        print("\n🧪 Testing model with sample inputs:")
        test_inputs = [
            "hello",
            "where is my order",
            "I want a refund",
            "what payment methods do you accept",
            "thank you"
        ]
        
        for test_input in test_inputs:
            prediction = self.model.predict([test_input])[0]
            confidence = np.max(self.model.predict_proba([test_input]))
            print(f"Input: '{test_input}' → Intent: {prediction} (Confidence: {confidence:.2f})")


def main():
    """
    Main training script.
    """
    print("="*60)
    print("   🤖 Chatbot Model Training")
    print("="*60)
    
    # Initialize trainer
    trainer = ChatbotTrainer('intents.json')
    
    # Train model
    model, intent_map = trainer.train()
    
    # Evaluate model
    trainer.evaluate_model()
    
    # Save model
    trainer.save_model()
    
    print("\n" + "="*60)
    print("✅ Training complete! You can now run chatbot_nlp.py")
    print("="*60)


if __name__ == "__main__":
    main()
