
import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import list
import requests
from groq import Groq
from dotenv import load_dotenv

# Çevre değişkenlerini yüklüyoruz
load_dotenv()

app = FastAPI(title="SEO Brief Generator API (Canli SERP Destekli)", version="2.0")

# Şifreler çevre değişkenlerinden (os.getenv) güvenle okunuyor
GROQ_KEY = os.getenv("GROQ_API_KEY") or os.getenv("GROQ_KEY")
SERPER_KEY = os.getenv("SERPER_KEY")

if not GROQ_KEY:
    raise RuntimeError("GROQ_API_KEY bulunamadı! Lütfen environment variable ayarlayın.")

# Groq İstemcisini Başlatıyoruz
client = Groq(api_key=GROQ_KEY)

# INPUT (Girdi) MODELİ
class BriefRequest(BaseModel):
    keyword: str = Field(..., description="Odaklanılacak anahtar kelime")
    language: str = Field("Türkçe", description="Rapor dili")
    target_audience: str = Field("Genel", description="Hedef kitle açıklaması")

@app.post("/api/v1/generate-brief")
def generate_brief(payload: BriefRequest):
    try:
        # Yapay zeka promptunu hazırlıyoruz
        prompt = f"""
        Aşağıdaki bilgilere göre profesyonel ve kapsamlı bir SEO içerik özeti (brief) hazırla:
        Anahtar Kelime: {payload.keyword}
        Dil: {payload.language}
        Hedef Kitle: {payload.target_audience}
        
        Lütfen yanıtı JSON formatında şu anahtarlarla dön:
        - baslik_onerileri
        - icerik_yapisi
        - anahtar_kelimeler
        - seo_ipuclari
        """
        
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-8b-8192",
            response_format={"type": "json_object"}
        )
        
        result_text = chat_completion.choices[0].message.content
        return json.loads(result_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"API Hatası: {str(e)}")