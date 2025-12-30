"""
Test Suite for Voice Assistant
Run tests to verify functionality of different components
"""

import unittest
from intent_processor import IntentProcessor
import numpy as np

class TestIntentProcessor(unittest.TestCase):
    """Test cases for the Intent Processor"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.processor = IntentProcessor()
    
    def test_greeting_intent(self):
        """Test greeting intent classification"""
        test_cases = [
            "hello",
            "hi there",
            "good morning",
            "hey"
        ]
        for text in test_cases:
            intent = self.processor.classify_intent(text)
            self.assertEqual(intent, 'greeting', f"Failed for: {text}")
    
    def test_farewell_intent(self):
        """Test farewell intent classification"""
        test_cases = [
            "goodbye",
            "bye",
            "see you later",
            "exit"
        ]
        for text in test_cases:
            intent = self.processor.classify_intent(text)
            self.assertEqual(intent, 'farewell', f"Failed for: {text}")
    
    def test_time_intent(self):
        """Test time intent classification"""
        test_cases = [
            "what time is it",
            "tell me the time",
            "current time please"
        ]
        for text in test_cases:
            intent = self.processor.classify_intent(text)
            self.assertEqual(intent, 'time', f"Failed for: {text}")
    
    def test_date_intent(self):
        """Test date intent classification"""
        test_cases = [
            "what's the date",
            "what day is it today",
            "tell me today's date"
        ]
        for text in test_cases:
            intent = self.processor.classify_intent(text)
            self.assertEqual(intent, 'date', f"Failed for: {text}")
    
    def test_calculation_intent(self):
        """Test calculation intent classification"""
        test_cases = [
            "calculate 5 plus 3",
            "what's 10 minus 4",
            "multiply 6 by 7",
            "divide 20 by 5"
        ]
        for text in test_cases:
            intent = self.processor.classify_intent(text)
            self.assertEqual(intent, 'calculation', f"Failed for: {text}")
    
    def test_joke_intent(self):
        """Test joke intent classification"""
        test_cases = [
            "tell me a joke",
            "make me laugh",
            "say something funny"
        ]
        for text in test_cases:
            intent = self.processor.classify_intent(text)
            self.assertEqual(intent, 'joke', f"Failed for: {text}")
    
    def test_extract_numbers(self):
        """Test number extraction from text"""
        test_cases = [
            ("add 5 and 10", [5.0, 10.0]),
            ("calculate 3.14 times 2", [3.14, 2.0]),
            ("what's 100 minus 50", [100.0, 50.0]),
        ]
        for text, expected in test_cases:
            numbers = self.processor.extract_numbers(text)
            self.assertEqual(numbers, expected, f"Failed for: {text}")
    
    def test_addition_calculation(self):
        """Test addition calculations"""
        response = self.processor.perform_calculation("add 5 plus 3")
        self.assertIn("8", response)
    
    def test_subtraction_calculation(self):
        """Test subtraction calculations"""
        response = self.processor.perform_calculation("subtract 10 minus 4")
        self.assertIn("6", response)
    
    def test_multiplication_calculation(self):
        """Test multiplication calculations"""
        response = self.processor.perform_calculation("multiply 6 times 7")
        self.assertIn("42", response)
    
    def test_division_calculation(self):
        """Test division calculations"""
        response = self.processor.perform_calculation("divide 20 by 5")
        self.assertIn("4", response)
    
    def test_division_by_zero(self):
        """Test division by zero handling"""
        response = self.processor.perform_calculation("divide 10 by 0")
        self.assertIn("cannot divide by zero", response.lower())
    
    def test_time_response(self):
        """Test time response generation"""
        response = self.processor.get_time()
        self.assertIn("time", response.lower())
        self.assertIsInstance(response, str)
    
    def test_date_response(self):
        """Test date response generation"""
        response = self.processor.get_date()
        self.assertIn("today", response.lower())
        self.assertIsInstance(response, str)
    
    def test_joke_response(self):
        """Test joke response generation"""
        response = self.processor.get_joke()
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 10)
    
    def test_preprocessing(self):
        """Test text preprocessing"""
        text = "Hello! How are YOU doing today?"
        tokens = self.processor.preprocess_text(text)
        
        # Check that tokens are lowercase and alphanumeric
        for token in tokens:
            self.assertTrue(token.isalnum())
            self.assertEqual(token, token.lower())
    
    def test_unknown_intent(self):
        """Test handling of unknown intents"""
        intent = self.processor.classify_intent("asdfghjkl qwerty")
        self.assertEqual(intent, 'unknown')
    
    def test_process_method(self):
        """Test the main process method"""
        test_cases = [
            "hello",
            "what time is it",
            "tell me a joke",
            "goodbye"
        ]
        for text in test_cases:
            response = self.processor.process(text)
            self.assertIsInstance(response, str)
            self.assertGreater(len(response), 0)

class TestVoiceAssistantComponents(unittest.TestCase):
    """Test cases for Voice Assistant components"""
    
    def test_audio_array_creation(self):
        """Test audio array creation"""
        sample_rate = 16000
        duration = 1  # 1 second
        audio = np.zeros(sample_rate * duration, dtype=np.float32)
        
        self.assertEqual(len(audio), sample_rate * duration)
        self.assertEqual(audio.dtype, np.float32)
    
    def test_audio_normalization(self):
        """Test audio normalization"""
        audio = np.random.randn(16000).astype(np.float32)
        
        # Normalize to [-1, 1]
        max_val = np.abs(audio).max()
        if max_val > 0:
            audio = audio / max_val
        
        self.assertLessEqual(np.abs(audio).max(), 1.0)

def run_tests():
    """Run all tests and display results"""
    print("=" * 70)
    print("Voice Assistant Test Suite")
    print("=" * 70)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestIntentProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestVoiceAssistantComponents))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print()
    
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed. Please review the output above.")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
