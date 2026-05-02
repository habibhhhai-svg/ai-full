# backend/main.py
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn
import os
import uuid
import requests
from PIL import Image
import io

# ========== إعداد التطبيق ==========
app = FastAPI(
    title="AI Video Ad System",
    description="نظام متكامل لتوليد الإعلانات بالذكاء الاصطناعي",
    version="2.0.0"
)

# ========== CORS (للسماح للواجهة الأمامية بالتواصل) ==========
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # في الإنتاج، استبدل بنطاق موقعك
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== نماذج البيانات (Pydantic Models) ==========
class GenerateRequest(BaseModel):
    feature: str  # "image", "video", "ad", "merge", "map3d"
    prompt: str
    product_image_url: Optional[str] = None

class JobStatus(BaseModel):
    job_id: str
    status: str  # "pending", "processing", "completed", "failed"
    result_url: Optional[str] = None
    error: Optional[str] = None

# ========== تخزين مؤقت للمهام (في الذاكرة) ==========
# في الإنتاج، استخدم Redis أو قاعدة بيانات
jobs_db = {}

# ========== الخدمات الأساسية ==========

def generate_image_from_text(prompt: str) -> str:
    """توليد صورة من النص باستخدام Pollinations.ai (مجاني)"""
    url = f"https://image.pollinations.ai/prompt/{prompt.replace(' ', '%20')}?width=1024&height=1024&nologo=true"
    return url

def generate_video_from_text(prompt: str) -> dict:
    """توليد فيديو من النص (مثال توضيحي - سيتم ربطه بـ API حقيقي لاحقاً)"""
    # TODO: ربط مع Kapwing أو Manus أو Replicate
    return {"success": False, "message": "خدمة الفيديو قيد التطوير"}

def generate_ad_from_product(product_image_url: str, prompt: str) -> dict:
    """توليد إعلان من صورة المنتج والنص"""
    # TODO: ربط مع ShortGenius أو مشابه
    return {"success": False, "message": "خدمة الإعلانات قيد التطوير"}

def merge_images(image_urls: list) -> dict:
    """دمج عدة صور في صورة واحدة (كولاج)"""
    # TODO: تنفيذ دمج الصور باستخدام PIL
    return {"success": False, "message": "خدمة دمج الصور قيد التطوير"}

def generate_3d_map(location: str) -> dict:
    """توليد خريطة ثلاثية الأبعاد من النص"""
    # TODO: ربط مع Maps3D.io أو Three.js + OSM
    return {"success": False, "message": "خدمة الخرائط ثلاثية الأبعاد قيد التطوير"}

# ========== نقاط النهاية (Endpoints) ==========

@app.get("/")
def root():
    return {
        "status": "online",
        "message": "خادم الذكاء الاصطناعي يعمل بنجاح 🚀",
        "version": "2.0.0",
        "features": ["image", "video", "ad", "merge", "map3d"]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/generate")
async def generate(request: GenerateRequest):
    """
    نقطة نهاية موحدة لجميع الميزات
    """
    feature = request.feature
    prompt = request.prompt
    
    if feature == "image":
        image_url = generate_image_from_text(prompt)
        return {"success": True, "feature": "image", "result_url": image_url}
    
    elif feature == "video":
        result = generate_video_from_text(prompt)
        return result
    
    elif feature == "ad":
        if not request.product_image_url:
            raise HTTPException(status_code=400, detail="مطلوب رابط صورة المنتج للإعلانات")
        result = generate_ad_from_product(request.product_image_url, prompt)
        return result
    
    elif feature == "merge":
        # نتوقع قائمة روابط صور في الـ prompt (مفصولة بفواصل)
        image_urls = [url.strip() for url in prompt.split(",")]
        result = merge_images(image_urls)
        return result
    
    elif feature == "map3d":
        result = generate_3d_map(prompt)
        return result
    
    else:
        raise HTTPException(status_code=400, detail=f"ميزة غير معروفة: {feature}")

@app.post("/api/generate-ad-with-file")
async def generate_ad_with_file(
    prompt: str = Form(...),
    product_image: UploadFile = File(...)
):
    """
    استقبال صورة المنتج كملف (بدلاً من رابط)
    """
    # حفظ الصورة مؤقتاً
    file_id = str(uuid.uuid4())
    file_path = f"data/{file_id}_{product_image.filename}"
    
    os.makedirs("data", exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(await product_image.read())
    
    # هنا يمكنك رفع الملف إلى Cloud Storage وإرجاع رابط عام
    # حالياً نعيد المسار المحلي (للتطوير فقط)
    return {
        "success": True,
        "message": "تم استلام صورة المنتج",
        "saved_path": file_path,
        "prompt": prompt
    }

@app.get("/api/job/{job_id}")
async def get_job_status(job_id: str):
    """الاستعلام عن حالة مهمة (للمهام الطويلة)"""
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="المهمة غير موجودة")
    return jobs_db[job_id]

# ========== تشغيل الخادم ==========
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8080,
        reload=True  # أطفئه في الإنتاج
    )