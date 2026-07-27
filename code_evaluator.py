import google.generativeai as genai
import json
import sys
import io
import traceback

def generate_leetcode_problem(topic, difficulty):
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        prompt = f"""
        Generate a coding interview problem. 
        Topic: {topic}
        Difficulty: {difficulty}
        
        Return ONLY a JSON object:
        {{
            "title": "Problem Title",
            "problem_statement": "Full description including examples and constraints"
        }}
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}

def evaluate_code(problem_context, candidate_code, language):
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        prompt = f"""
        Evaluate this candidate's code for a technical interview.
        Problem: {problem_context}
        Language: {language}
        Code:
        {candidate_code}
        
        Return ONLY a JSON object:
        {{
            "score": (integer 0-100),
            "time_complexity": "Big-O notation",
            "space_complexity": "Big-O notation",
            "feedback": "2-3 sentences on logic and edge cases",
            "is_optimal": true/false
        }}
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}

# def generate_technical_follow_up(problem_context, candidate_code, history, user_reply=None):
#     try:
#         model = genai.GenerativeModel('gemini-2.5-flash')
#         chat_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])
#         if user_reply:
#             chat_context += f"\nuser: {user_reply}"
            
#         prompt = f"""
#         Act as a Principal Software Engineer interviewing a candidate.
#         Problem: {problem_context}
#         Candidate Code: {candidate_code}
        
#         Conversation so far:
#         {chat_context}
        
#         Ask ONE concise follow-up question regarding edge cases, optimization, or constraints. Do not provide the answer.
#         """
#         response = model.generate_content(prompt)
#         return response.text
#     except Exception as e:
#         return f"Error connecting to interviewer: {e}"

def run_local_code(code, lang):
    if lang.lower() == "python":
        old_stdout = sys.stdout
        redirected_output = io.StringIO()
        sys.stdout = redirected_output
        try:
            # Use an isolated dictionary namespace
            local_namespace = {}
            exec(code, local_namespace)
            sys.stdout = old_stdout
            output = redirected_output.getvalue()
            return output if output else "Code executed successfully with no print output."
        except Exception:
            sys.stdout = old_stdout
            return traceback.format_exc()
    return f"Local execution for {lang} is currently mocked. Use Submit for AI Evaluation."