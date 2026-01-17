import os

# Set API key as environment variable before importing genai
os.environ['GOOGLE_API_KEY'] = 'AIzaSyDKwDFEfttbBm32qZ21oEkD8DFTAB1R3pU'

import google.generativeai as genai

def initialize_gemini():
    """Initialize Google Gemini API"""
    return genai.GenerativeModel('gemini-pro')

def get_gemini_model():
    """Get configured Gemini model instance"""
    return genai.GenerativeModel('gemini-pro')
