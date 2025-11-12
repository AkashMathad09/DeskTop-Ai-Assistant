import pyttsx3

print("Initializing speech engine...")

try:
    # --- THIS IS THE FIX ---
    # We are forcing it to use the 'sapi5' driver
    engine = pyttsx3.init('sapi5') 
except Exception as e:
    print(f"Failed to initialize engine: {e}")
    exit()

print("Engine initialized.")

voices = engine.getProperty('voices')
print(f"Found {len(voices)} voices.")

# Let's try to use your David voice (Voice 0)
engine.setProperty('voice', voices[0].id)
engine.setProperty('rate', 170)

print("Attempting to speak 'Hello, this is a test.'...")

engine.say("Hello, this is a test.")
engine.runAndWait()
engine.stop()

print("Test complete. Did you hear anything?")