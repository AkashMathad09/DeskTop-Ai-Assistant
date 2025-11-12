import os
import webbrowser
import datetime
import pywhatkit
import requests
import speech_recognition as sr
import pyttsx3
import google.generativeai as genai
import json
import pyautogui
import time
import glob 

# --- AI Configuration ---
# --- !!! ACTION REQUIRED !!! ---
# Paste your API Key here.
try:
    genai.configure(api_key="AIzaSyD0qwWYTTsGftwwJllub632OupQxuE1QI4")
except Exception as e:
    print(f"Error configuring AI: {e}. Did you forget to paste your API key?")

# --- Voice Engine Setup ---
def setup_speech_engine():
    try:
        # --- THE FIX ---
        # Explicitly initialize with the 'sapi5' driver
        engine = pyttsx3.init('sapi5')
    except Exception as e:
        print(f"CRITICAL ERROR: Failed to initialize 'sapi5' speech engine: {e}")
        print("Please ensure you are on Windows and have SAPI5 installed.")
        exit()

    voices = engine.getProperty('voices')
    print("--- Available Voices On Your System ---")
    for index, voice in enumerate(voices):
        print(f"Voice {index}: {voice.name} ({voice.id})")
    print("---------------------------------------")
    
    # --- YOUR VOICES (David and Zira) ARE SET! ---
    voice_map = {
        'jarvis': voices[0].id,  # Set to David (Voice 0)
        'friday': voices[2].id   # Set to Zira (Voice 2)
    }
    engine.setProperty('rate', 180)
    return engine, voice_map

# --- Shared Toolkit (Local Tools) ---
# --- AI-Enabled Tools (These are given to the AI) ---

def get_weather(city: str):
    """Gets the current weather for a specified city."""
    print(f"--- Tool: Calling get_weather(city={city}) ---")
    try:
        response = requests.get(f'https://wttr.in/{city}?format=%C+%t')
        if response.status_code == 200:
            return f"The weather in {city} is {response.text.strip()}."
        else:
            return "Sorry, I couldn't retrieve the weather."
    except requests.exceptions.RequestException:
        return "Sorry, I'm having trouble connecting."

def google_search(query: str):
    """Searches Google for a given query and opens the browser."""
    print(f"--- Tool: Calling google_search(query={query}) ---")
    try:
        pywhatkit.search(query)
        return f"I have searched for {query} and opened the results."
    except Exception as e:
        return f"Sorry, I was unable to perform the search. Error: {e}"

def type_message(message: str):
    """Types a given message on the keyboard."""
    print(f"--- Tool: Calling type_message(message={message}) ---")
    try:
        time.sleep(2) 
        pyautogui.typewrite(message)
        return "Message typed."
    except Exception as e:
        return f"Error typing message: {e}"

def press_enter():
    """Presses the Enter key."""
    print("--- Tool: Calling press_enter() ---")
    pyautogui.press('enter'); return "Enter key pressed."

def volume_up():
    """Increases the system volume."""
    print("--- Tool: Calling volume_up() ---")
    pyautogui.press('volumeup'); return "Volume increased."

def volume_down():
    """Decreases the system volume."""
    print("--- Tool: Calling volume_down() ---")
    pyautogui.press('volumedown'); return "Volume decreased."

def list_files(directory: str, file_extension: str = None):
    """Lists all files in a specified directory, optionally filtering by extension."""
    print(f"--- Tool: Calling list_files(directory={directory}) ---")
    try:
        if not os.path.isdir(directory):
            return f"Error: Directory '{directory}' does not exist."
        
        search_path = os.path.join(directory, f"*.{file_extension}") if file_extension else os.path.join(directory, "*")
        files = glob.glob(search_path)
        
        file_names = [os.path.basename(f) for f in files]
        
        if not file_names:
            return f"No files found in {directory}."
        
        return f"Files in {directory}: {', '.join(file_names)}"
    except Exception as e:
        return f"Error listing files: {e}"

def read_file(file_path: str):
    """Reads the text content of a specified file."""
    print(f"--- Tool: Calling read_file(file_path={file_path}) ---")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if len(content) > 500: # Don't read a giant file
            content = content[:500] + "... (content truncated)"
            
        return f"Content of {file_path}:\n{content}"
    except FileNotFoundError:
        return f"Error: File not found at {file_path}."
    except Exception as e:
        return f"Error reading file: {e}"

def create_folder(folder_path: str):
    """Creates a new folder (directory) at the specified path."""
    print(f"--- Tool: Calling create_folder(folder_path={folder_path}) ---")
    try:
        os.makedirs(folder_path, exist_ok=True)
        return f"Folder successfully created at {folder_path}."
    except Exception as e:
        return f"Error creating folder: {e}"

# --- Fast Local Tools (AI doesn't need to call these) ---
def open_notepad():
    os.system('notepad'); return "Opening Notepad."
def open_google():
    webbrowser.open('https://www.google.com'); return "Opening Google."
def open_youtube():
    webbrowser.open('https://www.youtube.com'); return "Opening YouTube."
def open_terminal():
    os.system('cmd'); return "Opening terminal."
def get_time():
    return f"The current time is {datetime.datetime.now().strftime('%I:%M %p')}."

# --- Initialize Engines ---
engine, voice_map = setup_speech_engine()
recognizer = sr.Recognizer()

# --- List of tools for the AI ---
AVAILABLE_TOOLS = [
    get_weather,
    google_search,
    type_message,
    press_enter,
    volume_up,
    volume_down,
    list_files,
    read_file,
    create_folder,
]

# --- AI Model and Memory Setup ---
try:
    model = genai.GenerativeModel(
        model_name='models/gemini-2.5-flash', # <-- *** THE FINAL FIX ***
        tools=AVAILABLE_TOOLS 
    )
    
    jarvis_system_prompt = (
        "You are Jarvis, a sophisticated and witty AI assistant... "
        "You have access to a set of tools... "
        "You must call these tools when needed... "
    )
    friday_system_prompt = (
        "You are Friday, a direct, efficient, and helpful AI assistant... "
        "You have access to a set of tools... "
        "You must call these tools when needed... "
    )
    
    jarvis_chat_session = model.start_chat(
        enable_automatic_function_calling=True, history=[]
    )
    jarvis_chat_session.send_message(f"SYSTEM_PROMPT: {jarvis_system_prompt}")

    friday_chat_session = model.start_chat(
        enable_automatic_function_calling=True, history=[]
    )
    friday_chat_session.send_message(f"SYSTEM_PROMPT: {friday_system_prompt}")

    print("AI Models and Chat Sessions initialized successfully.")
    
except Exception as e:
    print(f"CRITICAL ERROR: Could not initialize AI model. Error: {e}")
    exit()

# --- Core Speak/Listen Functions (No Changes) ---
def speak(text, personality='friday'):
    """Speaks the given text using the selected personality's voice."""
    print(f"{personality.title()}: {text}")
    try:
        engine.setProperty('voice', voice_map[personality])
        engine.stop()  # <-- NEW: Clear any leftover commands
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        # We add a print here so you can see if it's failing
        print(f"!!! ERROR IN SPEECH ENGINE: {e} !!!")

def listen_for_command():
    with sr.Microphone() as source:
        print("\nListening for wake word...")
        try:
            recognizer.adjust_for_ambient_noise(source, duration=3) 
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError: return None
        try:
            command = recognizer.recognize_google(audio).lower().strip()
            print(f"You said: {command}")
            return command
        except sr.UnknownValueError: return None
        except sr.RequestError:
            speak("I seem to be having trouble connecting to the network.", 'friday'); return None
        except Exception as e:
            print(f"Microphone error: {e}"); return None

# --- AI "Agent" Brain Function (No change) ---
def get_ai_agent_response(query, chat_session):
    try:
        response = chat_session.send_message(query)
        final_response = response.text.strip().replace('*', '')
        return final_response
    except Exception as e:
        print(f"Error communicating with AI agent: {e}")
        return "I'm sorry, I'm having trouble thinking right now."

# --- Main Assistant Loop (No change) ---
def main_loop():
    active_assistant = 'friday'
    active_chat_session = friday_chat_session
    speak(f"Assistant core is online.", active_assistant)
    
    while True:
        command = listen_for_command()
        if command is None: continue
        clean_command = None
        
        # Wake Word Logic
        if command.startswith('hey friday'):
            active_assistant = 'friday'; active_chat_session = friday_chat_session
            clean_command = command.replace('hey friday', '', 1).strip()
        elif command.startswith('friday'):
            active_assistant = 'friday'; active_chat_session = friday_chat_session
            clean_command = command.replace('friday', '', 1).strip()
        elif command.startswith('hey jarvis'):
            active_assistant = 'jarvis'; active_chat_session = jarvis_chat_session
            clean_command = command.replace('hey jarvis', '', 1).strip()
        elif command.startswith('jarvis'):
            active_assistant = 'jarvis'; active_chat_session = jarvis_chat_session
            clean_command = command.replace('jarvis', '', 1).strip()
        else:
            print(f"(Ignoring: '{command}')"); continue
        
        response = "" 
        
        # 1. Check FAST Local Tools First
        if 'exit' in clean_command or 'shut down' in clean_command:
            response = "Shutting down."; speak(response, 'jarvis'); break
        elif 'hello' in clean_command or 'hi' in clean_command:
            response = "Hello! How can I help?"
        elif 'time' in clean_command: response = get_time()
        elif 'open notepad' in clean_command: response = open_notepad()
        elif 'open google' in clean_command: response = open_google()
        elif 'open youtube' in clean_command: response = open_youtube()
        elif 'open terminal' in clean_command: response = open_terminal()
        
        # 2. If no tool matches, send to the AI AGENT
        else:
            if not clean_command:
                response = "Yes? How can I help?"
            else:
                print(f"No local tool found. Sending to AI Agent: '{clean_command}'")
                response = get_ai_agent_response(clean_command, active_chat_session)
            
        # 3. Speak the final response
        speak(response, active_assistant)

# --- Run the main loop ---
if __name__ == "__main__":
    main_loop()