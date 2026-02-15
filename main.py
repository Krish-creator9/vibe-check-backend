from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

app = FastAPI()

HF_API_KEY = os.getenv("HF_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

class FeedbackRequest(BaseModel):
    feedback: list[str]

def classify_feedback(text):
    url = "https://api-inference.huggingface.co/models/distilbert-base-uncased-finetuned-sst-2-english"
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    payload = {"inputs": text}
    
    response = requests.post(url, headers=headers, json=payload)
    result = response.json()
    
    if isinstance(result, list):
        label = result[0]['label']
    else:
        return "Concern"

    if label == "POSITIVE":
        return "Appreciation"
    elif any(word in text.lower() for word in ["should", "improve", "need", "add"]):
        return "Suggestion"
    else:
        return "Concern"

@app.get("/")
def home():
    return {"message": "Vibe Check API Running"}

@app.post("/analyze")
def analyze(data: FeedbackRequest):
    results = []
    
    for text in data.feedback:
        category = classify_feedback(text)
        
        supabase.table("feedback").insert({
            "text": text,
            "category": category
        }).execute()
        
        results.append({
            "text": text,
            "category": category
        })
        
    return results
