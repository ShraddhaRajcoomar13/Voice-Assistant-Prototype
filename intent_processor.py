"""
Intent Processor - Natural Language Understanding
Uses NLTK for intent classification and entity extraction
"""

import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import datetime
import random
import re

class IntentProcessor:
    def __init__(self):
        """Initialize NLTK components and download required data"""
        self._download_nltk_data()
        
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Define intent patterns and keywords
        self.intents = {
            'greeting': ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good evening'],
            'farewell': ['goodbye', 'bye', 'see you', 'farewell', 'exit', 'quit'],
            'time': ['time', 'clock', "what's the time", 'current time'],
            'date': ['date', 'today', 'day', "what's the date"],
            'weather': ['weather', 'temperature', 'forecast', 'rain', 'sunny'],
            'joke': ['joke', 'funny', 'laugh', 'humor'],
            'name': ['your name', 'who are you', 'what are you'],
            'help': ['help', 'assist', 'what can you do', 'capabilities'],
            'calculation': ['calculate', 'compute', 'add', 'subtract', 'multiply', 'divide', 'plus', 'minus'],
            'thank': ['thank', 'thanks', 'appreciate'],
        }
        
        self.responses = {
            'greeting': [
                "Hello! How can I assist you today?",
                "Hi there! What can I do for you?",
                "Greetings! How may I help you?"
            ],
            'farewell': [
                "Goodbye! Have a great day!",
                "See you later!",
                "Farewell! Come back soon!"
            ],
            'thank': [
                "You're welcome!",
                "Happy to help!",
                "Anytime! Glad I could assist."
            ],
            'name': [
                "I'm your voice assistant, powered by Whisper and NLTK.",
                "I'm a voice assistant here to help you.",
                "You can call me Voice Assistant!"
            ],
            'help': [
                "I can help you with time, date, weather information, tell jokes, do calculations, and answer general questions!",
                "I'm here to assist! I can tell you the time, date, perform calculations, tell jokes, and more.",
            ],
            'default': [
                "I'm not sure how to help with that. Could you rephrase?",
                "I didn't quite understand. Can you try asking differently?",
                "That's interesting, but I'm not sure how to respond to that yet."
            ]
        }
    
    def _download_nltk_data(self):
        """Download required NLTK data packages"""
        packages = ['punkt', 'stopwords', 'wordnet', 'averaged_perceptron_tagger']
        for package in packages:
            try:
                nltk.data.find(f'tokenizers/{package}')
            except LookupError:
                nltk.download(package, quiet=True)
    
    def preprocess_text(self, text):
        """Tokenize and lemmatize text"""
        tokens = word_tokenize(text.lower())
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                  if token.isalnum()]
        return tokens
    
    def classify_intent(self, text):
        """Classify the intent of the input text"""
        text_lower = text.lower()
        tokens = self.preprocess_text(text)
        
        # Check for exact phrase matches first
        for intent, keywords in self.intents.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return intent
        
        # Check for token matches
        for intent, keywords in self.intents.items():
            keyword_tokens = set()
            for keyword in keywords:
                keyword_tokens.update(word_tokenize(keyword.lower()))
            
            if keyword_tokens.intersection(set(tokens)):
                return intent
        
        return 'unknown'
    
    def extract_numbers(self, text):
        """Extract numbers from text for calculations"""
        # Find all numbers in the text
        numbers = re.findall(r'-?\d+\.?\d*', text)
        return [float(n) for n in numbers]
    
    def perform_calculation(self, text):
        """Perform basic arithmetic operations"""
        numbers = self.extract_numbers(text)
        text_lower = text.lower()
        
        if len(numbers) < 2:
            return "I need at least two numbers to calculate."
        
        num1, num2 = numbers[0], numbers[1]
        
        if any(word in text_lower for word in ['add', 'plus', 'sum']):
            result = num1 + num2
            return f"{num1} plus {num2} equals {result}"
        elif any(word in text_lower for word in ['subtract', 'minus', 'difference']):
            result = num1 - num2
            return f"{num1} minus {num2} equals {result}"
        elif any(word in text_lower for word in ['multiply', 'times', 'product']):
            result = num1 * num2
            return f"{num1} times {num2} equals {result}"
        elif any(word in text_lower for word in ['divide', 'divided by']):
            if num2 == 0:
                return "I cannot divide by zero."
            result = num1 / num2
            return f"{num1} divided by {num2} equals {result:.2f}"
        
        return "I understood the numbers but not the operation. Try add, subtract, multiply, or divide."
    
    def get_time(self):
        """Get current time"""
        now = datetime.datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}"
    
    def get_date(self):
        """Get current date"""
        now = datetime.datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}"
    
    def get_joke(self):
        """Return a random joke"""
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the scarecrow win an award? Because he was outstanding in his field!",
            "What do you call a bear with no teeth? A gummy bear!",
            "Why don't eggs tell jokes? They'd crack each other up!",
            "What do you call a fake noodle? An impasta!"
        ]
        return random.choice(jokes)
    
    def get_weather(self):
        """Placeholder for weather information"""
        return "I don't have real-time weather data access yet, but you can check your local weather service!"
    
    def process(self, text):
        """Main processing function - classify intent and generate response"""
        intent = self.classify_intent(text)
        
        # Handle specific intents
        if intent == 'time':
            return self.get_time()
        elif intent == 'date':
            return self.get_date()
        elif intent == 'joke':
            return self.get_joke()
        elif intent == 'weather':
            return self.get_weather()
        elif intent == 'calculation':
            return self.perform_calculation(text)
        elif intent in self.responses:
            return random.choice(self.responses[intent])
        else:
            return random.choice(self.responses['default'])

if __name__ == "__main__":
    # Test the intent processor
    processor = IntentProcessor()
    
    test_queries = [
        "Hello there!",
        "What time is it?",
        "Tell me a joke",
        "What's 15 plus 27?",
        "Goodbye!"
    ]
    
    for query in test_queries:
        print(f"Query: {query}")
        print(f"Response: {processor.process(query)}\n")
