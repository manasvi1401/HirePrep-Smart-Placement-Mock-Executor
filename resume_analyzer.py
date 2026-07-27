import google.generativeai as genai
import json
import PyPDF2
import docx

def extract_text_from_file(uploaded_file):
    try:
        if uploaded_file.name.endswith('.pdf'):
            reader = PyPDF2.PdfReader(uploaded_file)
            return "".join([page.extract_text() for page in reader.pages])
        elif uploaded_file.name.endswith(('.docx', '.doc')):
            doc = docx.Document(uploaded_file)
            return "\n".join([para.text for para in doc.paragraphs])
        return ""
    except Exception as e:
        return f"Error extracting text: {e}"

def analyze_resume(resume_text, jd_text):
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )
        prompt = f"""
        Act as an expert ATS (Applicant Tracking System) and Senior Technical Recruiter.
        Evaluate the following resume against the job description.
        
        Resume: {resume_text}
        Job Description: {jd_text}
        
        Return ONLY a JSON object with this exact structure:
        {{
            "ats_score": (integer 0-100),
            "improvement_roadmap": "A brief 2-3 sentence executive summary",
            "matched_skills": ["skill1", "skill2"],
            "missing_skills": ["skill1", "skill2"],
            "recommended_skills_to_learn": ["skill1", "skill2"],
            "red_flags": ["flag1", "flag2"] or ["None"],
            "resume_formatting_tips": ["tip1", "tip2"],
            "project_suggestions": ["idea1", "idea2"]
        }}
        """
        response = model.generate_content(prompt)
        return json.loads(response.text)
    except Exception as e:
        return {"error": str(e)}

def resume_chat_response(resume_text, jd_text, history):
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        formatted_history = "Chat History:\n"
        for msg in history:
            formatted_history += f"{msg['role'].capitalize()}: {msg['content']}\n"

        prompt = f"""
        You are an expert AI Career Coach. 
        Context:
        Resume: {resume_text[:2000]}...
        Job Description: {jd_text[:2000]}...
        
        {formatted_history}
        
        Respond directly, professionally, and helpfully to the user's last message. Provide actionable advice.
        """
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error communicating with AI Coach: {e}"