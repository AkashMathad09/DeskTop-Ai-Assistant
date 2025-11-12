import google.generativeai as genai
import os

# --- !!! PASTE YOUR API KEY HERE !!! ---
API_KEY = "AIzaSyD0qwWYTTsGftwwJllub632OupQxuE1QI4" 

try:
    genai.configure(api_key=API_KEY)

    print("--- Available Models for your API Key ---")

    for model in genai.list_models():
        if 'generateContent' in model.supported_generation_methods:
            print(f"--- Found a usable model! ---")
            print(f"Model name: {model.name}")
            print(f"   Description: {model.description}\n")

    print("-------------------------------------------")
    print("Please copy and paste this list in our chat.")

except Exception as e:
    print(f"An error occurred: {e}")