# ai_groq.py - lead qualification and email generation using Groq (Llama 3)

import json
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

# Initialize Groq client
client = None
if GROQ_API_KEY:
    try:
        client = Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        raise RuntimeError(f"Failed to initialize Groq client: {str(e)}")
else:
    # Will fail when functions are called if key is missing
    pass

def groq_completion(prompt, temperature=0.2, max_tokens=300):
    """
    Send a prompt to Groq and return the response text.
    Uses the model specified in .env (e.g., llama3-70b-8192).
    """
    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise RuntimeError(f"Groq API error: {str(e)}")

def qualify_lead(lead_dict):
    """
    Takes lead dict (name, company, email, raw_data) and returns (score, reason).
    Score is 0-100 based on B2B fit.
    """
    prompt = f"""
You are an AI lead qualification expert. Score this lead from 0 to 100 based on:
- Relevance to B2B SaaS/Automation (higher for tech, marketing, sales)
- Decision maker role (higher for founder, CEO, director, manager)
- Company size (higher for 10-500 employees)

Lead information:
Name: {lead_dict.get('name')}
Company: {lead_dict.get('company', 'Unknown')}
Email: {lead_dict.get('email')}
Additional data: {lead_dict.get('raw_data', '')}

Return ONLY a valid JSON object like: {{"score": 85, "reason": "Brief explanation"}}
No extra text, just the JSON.
"""
    response = groq_completion(prompt, temperature=0.1, max_tokens=150)
    # Parse JSON from response (Groq sometimes adds backticks)
    try:
        # Remove markdown code blocks if present
        if response.startswith("```json"):
            response = response[7:]
        if response.endswith("```"):
            response = response[:-3]
        result = json.loads(response.strip())
        score = int(result.get('score', 50))
        reason = result.get('reason', 'AI evaluated')
    except json.JSONDecodeError:
        # Fallback: try to extract numbers
        import re
        numbers = re.findall(r'\d+', response)
        score = int(numbers[0]) if numbers else 50
        reason = "AI response parsed with fallback"
    return score, reason

def generate_outreach(lead_dict, product_desc="AI-powered lead generation automation"):
    """
    Generate a personalized email draft for a lead.
    """
    prompt = f"""
Write a short, professional B2B sales email (max 150 words) to {lead_dict.get('name')} at {lead_dict.get('company')}.
Our product: {product_desc}.
Tone: helpful, not pushy. Include a clear call to action to book a 15-minute demo.
Personalize based on their company: {lead_dict.get('company')}.
"""
    email_content = groq_completion(prompt, temperature=0.7, max_tokens=400)
    return email_content