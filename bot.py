import time
import pyautogui
import pyperclip
import requests
from pynput import keyboard as kb
import numpy as np
import cv2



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

running = True

def scan(nearest_point):
    gx, gy = 600, 400        # <== replace with your reference point

    # --- colour range of receiver bubble (light green in default theme) ---
    # Grab a screenshot and use a colour-picker to find the real BGR values on your system.
    target_bgr  = np.array([170, 255, 195])  # example!
    tolerance   = 40

    # take one screenshot of the whole screen
    screenshot = pyautogui.screenshot()
    frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    # create a mask for pixels in the desired colour range
    lower = np.clip(target_bgr - tolerance, 0, 255)
    upper = np.clip(target_bgr + tolerance, 0, 255)
    mask = cv2.inRange(frame, lower, upper)

    # find contours of all colour patches
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        print("No bubble-coloured region found.")
        raise SystemExit

    nearest_point = None
    nearest_dist  = float("inf")

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        cx, cy = x + w//2, y + h//2
        dist = ((gx - cx)**2 + (gy - cy)**2)**0.5
        if dist < nearest_dist:
            nearest_dist = dist
            nearest_point = (cx, cy)


def on_press(key):
    global running
    if key == kb.Key.esc:     # press ESC to stop
        running = False
        return False          # stop the listener itself

listener = kb.Listener(on_press=on_press)
listener.start()

def is_last_message_from_sender(chat_log, sender_name="User"):
    # Split the chat log into individual messages
    messages = chat_log.strip().split("/2025] ")[-1]
    if sender_name in messages:
        return False   
    return running

# Click on the icon at (851, 747)
pyautogui.click(851, 747)

while running:

    # --- Safety: short pause between actions ---
    pyautogui.PAUSE = 1.0

    # Small delay to give you time to switch to the right screen
    time.sleep(5)

    gx, gy = 434, 127        # <== replace with your reference point

    # --- colour range of receiver bubble (light green in default theme) ---
    # Grab a screenshot and use a colour-picker to find the real BGR values on your system.
    target_bgr  = np.array([51, 49, 45])  # example!
    tolerance   = 40

    # take one screenshot of the whole screen
    screenshot = pyautogui.screenshot()
    frame = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)

    # create a mask for pixels in the desired colour range
    lower = np.clip(target_bgr - tolerance, 0, 255)
    upper = np.clip(target_bgr + tolerance, 0, 255)
    mask = cv2.inRange(frame, lower, upper)

    # find contours of all colour patches
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        print("No bubble-coloured region found.")
        raise SystemExit

    nearest_point = None
    nearest_dist  = float("inf")

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        cx, cy = x + w//2, y + h//2
        dist = ((gx - cx)**2 + (gy - cy)**2)**0.5
        if dist < nearest_dist:
            nearest_dist = dist
            nearest_point = (cx, cy)


    if nearest_point:
        # move and click the real mouse
        pyautogui.moveTo(nearest_point[0], nearest_point[1], duration=0.3)
        # Drag to select area from (430, 121) to (1344, 711)
        # pyautogui.moveTo(434, 127)
        pyautogui.dragTo(1332, 666, duration=3, button='left')

        # Copy the selection (Ctrl + C)
        pyautogui.hotkey('ctrl', 'c')

        # Wait briefly to ensure clipboard updated
        time.sleep(0.5)
        pyautogui.click(434, 127)

        # Get clipboard text into a Python variable
        chat_history = pyperclip.paste()

        print("Copied text:")
        print(chat_history)


        # Payload: conversation
        if is_last_message_from_sender(chat_history):
            payload = {
                "model": "sonar",   # supported model
                "messages": [
                    {"role": "system", "content": "You are a person named cat who speaks odia, hindi as well as english and you are friendly and uses emojis too when necessary. He is from India, Odisha, Sambalpur. You analyze chat history and respond like Sonu. Act like you are Sonu and reply as you are Sonu, if someone talk with you in odia then talk in odia, if they talk in hindi then reply in hindi and if they talk in english reply in english, try to reply in short lines like chats, not in paragraphs. Do not explain what's happening in the chat and do not start like this [21:02, 12/6/2025] Akank:"},
                    {"role": "user", "content": chat_history}
                ]
                    

            try:
                response = requests.post(url, headers=headers, json=payload)
                response.raise_for_status()  # raise exception for HTTP errors

                data = response.json()
                
                # Safely print the assistant's reply
                if "choices" in data and len(data["choices"]) > 0:
                    reply = data["choices"][0]["message"]["content"]
                    pyperclip.copy(reply)
                    print()

                    # Step 5: Click at coordinates
                    pyautogui.click(586, 699)
                    time.sleep(1)  # Wait for 1 second to ensure the click is registered

                    # Step 6: Paste the text
                    pyautogui.hotkey('ctrl', 'v')
                    time.sleep(1)  # Wait for 1 second to ensure the paste command is completed

                    # Step 7: Press Enter
                    pyautogui.press('enter')


                else:
                    print("No response choices returned:", data)

            except requests.exceptions.JSONDecodeError:
                print("Invalid JSON response:", response.text)
            except requests.exceptions.RequestException as e:
                print("Request failed:", e)

