from fastapi import FastAPI
from pydantic import BaseModel
from rag_model import get_saha_response

app = FastAPI(title="SAHA AI API")

# تعريف شكل البيانات اللي الموبايل هيبعتها
class UserQuery(BaseModel):
    message: str

@app.get("/")
def home():
    return {"message": "Welcome to SAHA AI Server"}

@app.post("/ask")
def ask_saha(query: UserQuery):
    # استدعاء الموديل اللي تعبنا فيه
    ai_response = get_saha_response(query.message)
    
    # هنا ممكن نعمل "تنظيف" سريع للرد لو فيه كلمات إنجليزية غريبة
    cleaned_response = ai_response.replace("hospital", "المستشفى").replace("doctor", "الطبيب")
    
    return {
        "status": "success",
        "answer": cleaned_response
    }

# تشغيل السيرفر: uvicorn main:app --reload