import speech_recognition as sr
import os
from gtts import gTTS
import base64

def transcribe_audio(audio_bytes: bytes) -> str:
    """Converts user's spoken audio into text."""
    temp_filename = "temp_candidate_answer.wav"
    try:
        with open(temp_filename, "wb") as f:
            f.write(audio_bytes)
            
        recognizer = sr.Recognizer()
        with sr.AudioFile(temp_filename) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return text

    except sr.UnknownValueError:
        return "error: Could not understand the audio. Please speak clearly."
    except Exception as e:
        return f"error: {str(e)}"
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

def generate_ai_audio(text: str, speaker: str = "default") -> str:
    """Converts text to speech, applying different accents based on the speaker."""
    audio_file = "ai_response.mp3"
    
    # Map speakers to different regional accents for realism
    accents = {
        "Moderator": "com",   # US English
        "Amit": "co.in",      # Indian English
        "Priya": "co.uk",     # UK English
        "Rohan": "com.au",    # Australian English
        "Sneha": "ie",        # Irish English
        "default": "com"
    }
    
    tld_choice = accents.get(speaker, "com")
    
    try:
        tts = gTTS(text=text, lang='en', tld=tld_choice, slow=False)
        tts.save(audio_file)
        return audio_file
    except Exception as e:
        print(f"Audio generation failed: {e}")
        return None