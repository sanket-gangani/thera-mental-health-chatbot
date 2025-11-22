import google.generativeai as genai
import os

# Configure Gemini API
genai.configure(api_key="AIzaSyDLtGn7lmb51nP-pVG3skvu-PvuHPl8jRI")
model = genai.GenerativeModel("gemini-2.5-flash-lite")

try:
    response = model.generate_content("Hello, are you working?")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
