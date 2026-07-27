import google.generativeai as genai
import json
import random
from google.api_core.exceptions import ResourceExhausted

def get_gd_topic() -> str:
    """Generates a dynamic GD topic with a robust fallback list."""
    fallback_topics = [
        "Controversial: Should Artificial Intelligence be heavily regulated by governments?",
        "Situational: You are a crew on a sinking ship with only one lifeboat. How do you decide who goes?",
        "Philosophical: Is the pursuit of happiness the ultimate goal of human life?",
        "General: The impact of remote work on global corporate culture."
    ]
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content("Provide a single, highly debatable, modern technology or business Group Discussion topic (under 15 words). Do not include quotes or extra text.")
        return response.text.strip().replace('"', '')
    except:
        return random.choice(fallback_topics)

def gd_chat_response(topic: str, chat_history: list) -> dict:
    """Simulates 1 turn of a Group Discussion with distinct AI personas."""
    try:
        model = genai.GenerativeModel(
            'gemini-1.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Flatten the history for the multi-party context
        transcript = ""
        for msg in chat_history:
            role = "Candidate" if msg["role"] == "user" else msg.get("speaker", "AI")
            transcript += f"{role}: {msg['content']}\n"

        prompt = f"""
        You are simulating a Group Discussion. 
        Topic: '{topic}'
        
        The participants are:
        1. Moderator (Professional, guides the discussion, keeps time)
        2. Amit (Analytical, data-driven)
        3. Priya (Diplomatic, focuses on empathy and team consensus)
        4. Rohan (Confident, sometimes aggressive, plays devil's advocate)
        5. Sneha (Creative, out-of-the-box thinker)
        6. Candidate (The real human user)

        Here is the transcript so far:
        {transcript}

        Read the flow of the conversation, then choose EXACTLY ONE AI participant (Moderator, Amit, Priya, Rohan, or Sneha) to speak next. 
        They should react naturally to the last speaker, agree, disagree, or bring up a new point. Do not let the Moderator dominate unless opening or closing.
        
        Return ONLY a valid JSON object exactly like this:
        {{
            "speaker": "<Name of the chosen AI speaker>",
            "content": "<Their spoken response, max 3 sentences>"
        }}
        """
        
        response = model.generate_content(prompt)
        return json.loads(response.text)
        
    except ResourceExhausted:
        return {"speaker": "System", "content": "Rate limit reached. Please wait 40 seconds before continuing the discussion."}
    except Exception as e:
        return {"speaker": "System", "content": f"Connection lost: {e}"}

def evaluate_gd_transcript(chat_history: list) -> dict:
    """Grades the user's participation in the GD and outputs detailed feedback."""
    try:
        model = genai.GenerativeModel(
            'gemini-1.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        transcript = "\n".join([f"{'Candidate' if msg['role'] == 'user' else msg.get('speaker', 'AI')}: {msg['content']}" for msg in chat_history])
        
        # Check if the user actually said anything
        user_participated = any(msg['role'] == 'user' for msg in chat_history)
        if not user_participated:
            return {
                "score": 0, 
                "strengths": ["None"], 
                "areas_to_improve": ["Active Participation"], 
                "feedback": "You did not participate in the discussion. Speak up next time!"
            }

        prompt = f"""
        Read this Group Discussion transcript and grade the 'Candidate'.
        Transcript:
        {transcript}
        
        Evaluate them on: Leadership, Listening, Logical reasoning, and Articulation.
        
        Return ONLY a valid JSON object:
        {{
            "score": <int 0-100 based on their overall performance>,
            "strengths": ["<point 1>", "<point 2>"],
            "areas_to_improve": ["<point 1>", "<point 2>"],
            "feedback": "<2-3 sentences summarizing their participation>"
        }}
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
        
    except ResourceExhausted:
        return {
            "score": 0, 
            "strengths": [], 
            "areas_to_improve": [], 
            "feedback": "Rate limit reached. Please wait a minute and try submitting again."
        }
    except Exception as e:
        return {
            "score": 0, 
            "strengths": [], 
            "areas_to_improve": [], 
            "feedback": f"Error evaluating transcript: {str(e)}"
        }