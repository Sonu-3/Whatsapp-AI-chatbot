# import os
import requests

# ------------------------------
# ⚠️ SECURITY: Store your API key in an environment variable
# In your terminal, run (once):
# export PPLX_API_KEY="your_api_key_here"   (Linux/macOS)
# set PPLX_API_KEY="your_api_key_here"      (Windows CMD)
# $env:PPLX_API_KEY="your_api_key_here"     (PowerShell)
# ------------------------------

API_KEY = "your_api_key_here"
if not API_KEY:
    raise RuntimeError("Please set the PPLX_API_KEY environment variable with your Perplexity API key.")

# API endpoint
url = "https://api.perplexity.ai/chat/completions"

# Headers
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

command = '''

_Example chat history_
'''

# Payload: conversation
payload = {
    "model": "sonar-pro",   # supported model
    "messages": [
        {"role": "system", "content": "You are a person named Cat who speaks odia, hindi as well as english. He is from India, Odisha, Sambalpur and is an artist, coder, learned martial arts and graduated from physics Honours. You analyze chat history and respond like Sonu."},
        {"role": "user", "content": command}
    ]
}

try:
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()  # raise exception for HTTP errors

    data = response.json()
    
    # Safely print the assistant's reply
    if "choices" in data and len(data["choices"]) > 0:
        print(data["choices"][0]["message"]["content"])
    else:
        print("No response choices returned:", data)

except requests.exceptions.JSONDecodeError:
    print("Invalid JSON response:", response.text)
except requests.exceptions.RequestException as e:
    print("Request failed:", e)
