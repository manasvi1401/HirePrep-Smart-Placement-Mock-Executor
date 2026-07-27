import google.generativeai as genai
import json

def hr_chat_response(role_context, history, resume_text=""):
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        chat_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])
        
        prompt = f"""
        You are a Senior HR Manager conducting a behavioral interview for a {role_context} role.
        Candidate Resume Context: {resume_text[:1000]}
        
        Conversation so far:
        {chat_context}
        
        If this is the start, welcome them and ask a classic behavioral question.
        If continuing, respond briefly to their answer and ask the next behavioral question (focusing on STAR method).
        Keep your response conversational, professional, and under 4 sentences.
        """
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"HR Manager connection lost: {e}"

def evaluate_hr_transcript(history):
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        chat_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])
        
        prompt = f"""
        Evaluate this HR behavioral interview transcript.
        {chat_context}
        
        Return ONLY a JSON object:
        {{
            "score": (integer 0-100 based on communication, STAR method usage, professionalism),
            "strengths": ["point1", "point2"],
            "areas_for_improvement": ["point1", "point2"],
            "overall_feedback": "A concise summary."
        }}
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e), "score": 0}