import google.generativeai as genai

# Configure with the API key
genai.configure(api_key='AIzaSyAaDTySO76BxCEPya6UiM4-kVsDcgrlaO8')

# List available models
print("Listing available Gemini models...")
try:
    models = genai.list_models()
    for model in models:
        print(f"Model: {model.name}")
        print(f"Display Name: {model.display_name}")
        print(f"Description: {model.description}")
        print(f"Supported Methods: {model.supported_generation_methods}")
        print("-" * 50)
except Exception as e:
    print(f"Error listing models: {e}")

# Try different models
models_to_try = ['gemini-pro', 'gemini-1.5-pro', 'gemini-1.0-pro', 'gemini-1.5-flash', 'gemini-1.5-pro-latest', 'gemini-1.5-flash-latest']

for model_name in models_to_try:
    print(f"\nTrying model: {model_name}")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Hello")
        print(f"✓ {model_name} works!")
        print(f"Response: {response.text[:100]}...")
    except Exception as e:
        print(f"✗ {model_name} failed: {e}")
