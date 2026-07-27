import google.generativeai as genai
import json

def generate_aptitude_test(topic, difficulty, count=1):
    try:
        # Enforce JSON output at the API level with the correct active model
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        
        prompt = f"""
        Generate {count} multiple-choice question(s) for a placement aptitude test.
        Topic: {topic}
        Difficulty: {difficulty}
        
        You must return ONLY a JSON array of objects.
        Structure:
        [
            {{
                "question": "The question text",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_answer": "Option B",
                "explanation": "Brief explanation of the logic."
            }}
        ]
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception as e:
        # Return empty list to trigger the fail-safe in app.py
        print(f"Aptitude Gen Error: {e}")
        return []