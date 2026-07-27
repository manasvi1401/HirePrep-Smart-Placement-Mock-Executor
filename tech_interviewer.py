import google.generativeai as genai
import json
from google.api_core.exceptions import ResourceExhausted

def tech_chat_response(role_context: str, history: list, resume_text: str = "") -> str:
    """Handles the technical interview with native chat memory and flexible role context."""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Format the Streamlit history into Gemini's native chat format
        formatted_history = []
        for msg in history:
            gemini_role = "model" if msg["role"] == "assistant" else "user"
            formatted_history.append({"role": gemini_role, "parts": [msg["content"]]})
            
        # Start a native chat session for better context retention
        chat = model.start_chat(history=formatted_history)
        
        # Cap resume text to prevent token overflow
        resume_context = f"\n\nCandidate Resume Context:\n{resume_text[:1000]}" if resume_text else ""
        
        # Determine if this is the first message or a follow-up
        if not history:
            prompt = f"""
            You are a Staff Engineer conducting a technical CS fundamentals interview for a {role_context} position.
            {resume_context}
            
            Ask your first highly technical question to start the interview. 
            Do not write code for them. Be concise and conversational (under 4 sentences). Do not include greetings.
            """
        else:
            prompt = f"""
            You are a Staff Engineer conducting a technical interview for a {role_context} position.
            Review the candidate's previous answer.
            1. If their answer is incomplete, ask 1-2 follow-up questions to dig deeper into the concepts.
            2. If they have answered well, pivot to a new technical topic related to the role.
            
            Challenge their assumptions. Do not write code for them. Keep it conversational and brief (under 4 sentences).
            """
            
        response = chat.send_message(prompt)
        return response.text
        
    except ResourceExhausted:
        return "⏳ System Notice: Rate limit reached. Please wait 40 seconds and try again."
    except Exception as e:
        return f"⚠️ Interviewer connection lost: {e}"

def evaluate_tech_transcript(history: list) -> dict:
    """Grades the entire interview transcript at the end."""
    try:
        # Enforce JSON output at the model configuration level
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Flatten the history for the evaluation prompt
        chat_context = "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in history])
        
        prompt = f"""
        Evaluate this Technical interview transcript for a candidate.
        
        Transcript:
        {chat_context}
        
        Return ONLY a valid JSON object matching this exact structure:
        {{
            "score": <integer 0-100 based on technical accuracy and depth of knowledge>,
            "strengths": ["<strength 1>", "<strength 2>"],
            "knowledge_gaps": ["<gap 1>", "<gap 2>"],
            "overall_feedback": "<A concise 2-3 sentence summary of their performance>"
        }}
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
        
    except ResourceExhausted:
        return {
            "score": 0, 
            "strengths": [], 
            "knowledge_gaps": [], 
            "overall_feedback": "Rate limit reached. Please wait a minute and try submitting again."
        }
    except Exception as e:
        return {
            "score": 0, 
            "strengths": [], 
            "knowledge_gaps": [], 
            "overall_feedback": f"Error parsing transcript: {str(e)}"
        }