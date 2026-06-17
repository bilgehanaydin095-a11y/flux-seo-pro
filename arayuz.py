
import streamlit as st
import requests
from supabase import create_client, Client
from fpdf import FPDF
import json
from serpapi import GoogleSearch

# 1. BAĞLANTI AYARLARI (Şifreler Streamlit Secrets'dan güvenle okunacak)
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
SERPAPI_KEY = st.secrets["SERPAPI_KEY"]

@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    supabase: Client = init_supabase()
except Exception:
    st.error("Supabase bağlantı ayarları eksik!")

# KESİN ÇÖZÜMLÜ TÜRKÇE KARAKTER TEMİZLEME FONKSİYONU (BÜYÜK İ DAHİL)
def turkce_duzelt(metin):
    kaynak = "şçğüöıŞÇĞÜÖİ’‘””\"\"–—•"
    hedef  = "scguoiSCGUOI''''''--*"
    tablo = str.maketrans(kaynak, hedef)
    metin_temiz = str(metin).translate(tablo)
    # Büyük İ harfini garantiye almak için ekstra replace
    metin_temiz = metin_temiz.replace("İ", "I").replace("ı", "i")
    return metin_temiz.encode('ascii', 'ignore').decode('ascii')

# SERPAPI ILE GERÇEK ZAMANLI RAKİP ANALİZİ
def get_live_competitors(keyword, lang):
    try:
        gl_param = "tr" if lang == "Türkçe" else "us"
        hl_param = "tr" if lang == "Türkçe" else "en"
        
        search = GoogleSearch({
            "q": keyword,
            "location": "Turkey" if lang == "Türkçe" else "United States",
            "hl": hl_param,
            "gl": gl_param,
            "api_key": SERPAPI_KEY
        })
        results = search.get_dict()
        organic_results = results.get("organic_results", [])
        
        competitors = []
        for item in organic_results[:5]:
            competitors.append({
                "position": item.get("position"),
                "title": item.get("title"),
                "link": item.get("link")
            })
        return competitors
    except Exception as e:
        print(f"SerpApi hatası: {e}")
        return []

# A PLUS PREMIUM PDF TASARIM SINIFI
class PremiumPDF(FPDF):
    def __init__(self, keyword, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.keyword = keyword

    def header(self):
        self.set_fill_color(15, 23, 42)
        self.rect(0, 0, 210, 25, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Arial", "B", 14)
        self.set_xy(12, 8)
        self.cell(0, 10, "FLUXBRIEF // AI SEO GENERATOR", ln=False)
        self.set_font("Arial", "", 9)
        self.set_xy(150, 8)
        self.cell(0, 10, "PREMIUM REPORT", ln=False, align="R")
        self.set_y(35)

    def footer(self):
        self.set_y(-15)
        self.set_draw_color(226, 232, 240)
        self.line(12, self.get_y(), 198, self.get_y())
        self.set_text_color(100, 116, 139)
        self.set_font("Arial", "I", 8)
        self.set_x(12)
        self.cell(0, 10, f"Hedef Kelime: {turkce_duzelt(self.keyword.upper())}", ln=False)
        self.set_x(12)
        self.cell(0, 10, f"Sayfa {self.page_no()}", ln=False, align="R")

# PDF ÜRETME FONKSİYONU (DÜZELTİLMİŞ)
def generate_pdf(data, keyword, competitors=None):
    pdf = PremiumPDF(keyword=keyword)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    
    # Ana Başlık Alanı
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Arial", "B", 20)
    pdf.cell(0, 12, "STRATEJIK SEO ANALIZ RAPORU", ln=True)
    
    pdf.set_text_color(6, 182, 212)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 8, f"Fokus: {turkce_duzelt(keyword.upper())}", ln=True)
    
    pdf.set_draw_color(6, 182, 212)
    pdf.line(12, pdf.get_y() + 4, 198, pdf.get_y() + 4)
    pdf.ln(12)
    
    # RAKİP TABLOSU
    if competitors:
        pdf.set_fill_color(6, 182, 212)
        pdf.rect(12, pdf.get_y(), 4, 8, "F")
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Arial", "B", 11)
        pdf.set_x(18)
        pdf.cell(0, 8, "GOOGLE CANLI RAKIP ANALIZI (ILK 5)", ln=True)
        pdf.ln(4)
        
        pdf.set_fill_color(241, 245, 249)
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Arial", "B", 9)
        pdf.set_x(12)
        pdf.cell(15, 7, "Sira", border=1, ln=False, fill=True, align="C")
        pdf.cell(85, 7, "Rakip Sayfa Basligi", border=1, ln=False, fill=True)
        pdf.cell(86, 7, "URL Adresi", border=1, ln=True, fill=True)
        
        pdf.set_font("Arial", "", 8)
        pdf.set_text_color(51, 65, 85)
        for comp in competitors:
            pdf.set_x(12)
            pdf.cell(15, 6, str(comp['position']), border=1, ln=False, align="C")
            pdf.cell(85, 6, turkce_duzelt(comp['title'][:50]), border=1, ln=False)
            pdf.cell(86, 6, str(comp['link'][:55]), border=1, ln=True)
        pdf.ln(10)
    
    # YAPAY ZEKA KARTLARI
    for key, value in data.items():
        if key == "live_serp":
            continue
        current_y = pdf.get_y()
        pdf.set_fill_color(6, 182, 212)
        pdf.rect(12, current_y, 4, 8, "F")
        
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Arial", "B", 11)
        pdf.set_x(18)
        pdf.cell(0, 8, turkce_duzelt(key.replace('_', ' ').upper()), ln=True)
        pdf.ln(2)
        
        pdf.set_text_color(51, 65, 85)
        pdf.set_font("Arial", "", 10)
        pdf.set_x(18)
        
        temiz_icerik = turkce_duzelt(str(value))
        pdf.multi_cell(180, 5.5, temiz_icerik)
        pdf.ln(8)
        
    # Bytearray format çakışmasını engelleyen güvenli çıkış alanı
    pdf_output_data = pdf.output(dest='S')
    if isinstance(pdf_output_data, bytearray):
        pdf_output_data = bytes(pdf_output_data)
        
    return pdf_output_data

# KREDİ FONKSİYONLARI
def get_or_create_credit(user):
    try:
        res = supabase.table("kullanici_kredileri").select("kredi").eq("user_id", user.id).execute()
        if res.data:
            return res.data[0]["kredi"]
        else:
            data = {"user_id": user.id, "email": user.email, "kredi": 5}
            supabase.table("kullanici_kredileri").insert(data).execute()
            return 5
    except Exception as e:
        st.error(f"Veritabanından kredi okunurken hata oluştu: {e}")
        return 0

def decrease_credit(user, mevcut_kredi):
    try:
        yeni_kredi = mevcut_kredi - 1
        supabase.table("kullanici_kredileri").update({"kredi": yeni_kredi}).eq("user_id", user.id).execute()
        return yeni_kredi
    except Exception as e:
        st.error(f"Kredi güncellenirken hata oluştu: {e}")
        return mevcut_kredi

def save_report_to_db(user_id, keyword, audience, lang, report_json):
    try:
        report_data = {
            "user_id": user_id,
            "keyword": keyword,
            "target_audience": audience,
            "language": lang,
            "report_data": report_json
        }
        supabase.table("seo_raporlari").insert(report_data).execute()
    except Exception as e:
        st.error(f"Rapor arşive kaydedilirken hata oluştu: {e}")

# TEMA VE TASARIM
st.set_page_config(page_title="FluxBrief - AI SEO Brief Generator", page_icon="🔍", layout="wide")
st.markdown("""
    <style>
    .stApp { background: linear-gradient(135deg, #071026 0%, #0d1b3e 100%); color: #ffffff; }
    .main-title { font-size: 42px; font-weight: bold; text-align: center; color: #ffffff; margin-bottom: 5px; }
    .seo-card {
        background: rgba(255, 255, 255, 0.05); border-left: 5px solid #00f2fe;
        padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }
    .card-title { font-size: 20px; font-weight: bold; color: #00f2fe; margin-bottom: 10px; }
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #ff4e50 0%, #f9d423 100%) !important;
        color: white !important; font-weight: bold !important; border: none !important;
        border-radius: 8px !important; width: 100% !important; height: 48px !important;
        box-shadow: 0 4px 15px rgba(255, 78, 80, 0.4);
    }
    .kredi-text { text-align: right; font-weight: bold; color: #00f2fe; margin-bottom: 10px; }
    </style>
""", unsafe_allow_html=True)

if "user" not in st.session_state:
    st.session_state.user = None
if "api_data" not in st.session_state:
    st.session_state.api_data = None
if "current_keyword" not in st.session_state:
    st.session_state.current_keyword = None

# GİRİŞ SİSTEMİ
if st.session_state.user is None:
    st.markdown('<div class="main-title">🔒 FluxBrief Giriş Paneli</div>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["🔑 Giriş Yap", "📝 Kayıt Ol"])
    with tab1:
        giris_email = st.text_input("E-posta Adresi", key="login_email")
        giris_sifre = st.text_input("Şifre", type="password", key="login_pass")
        if st.button("Sisteme Giriş Yap"):
            try:
                res = supabase.auth.sign_in_with_password({"email": giris_email, "password": giris_sifre})
                st.session_state.user = res.user
                st.success("Giriş başarılı!")
                st.rerun()
            except Exception as e:
                st.error(f"Giriş Başarısız: {e}")
    with tab2:
        kayit_email = st.text_input("E-posta Adresi", key="reg_email")
        kayit_sifre = st.text_input("Şifre (En az 6 karakter)", type="password", key="reg_pass")
        if st.button("Hesap Oluştur"):
            try:
                res = supabase.auth.sign_up({"email": kayit_email, "password": kayit_sifre})
                st.success("Kayıt başarılı!")
            except Exception as e:
                st.error(f"Kayıt Hatası: {e}")
else:
    user_email = st.session_state.user.email
    kalan_kredi = get_or_create_credit(st.session_state.user)

    col_mail, col_cikis = st.columns([6, 1])
    with col_mail:
        st.write(f"👋 Hoş geldiniz, **{user_email}**")
    with col_cikis:
        if st.button("🚪 Çıkış Yap"):
            supabase.auth.sign_out()
            st.session_state.user = None
            st.session_state.api_data = None
            st.session_state.current_keyword = None
            st.rerun()

    st.markdown('<div class="main-title">🔍 FluxBrief SEO Jeneratörü</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kredi-text">🔋 Kalan Krediniz: {kalan_kredi} Rapor</div>', unsafe_allow_html=True)

    main_tab1, main_tab2 = st.tabs(["✨ Yeni Rapor Üret", "📂 Geçmiş Raporlarım"])

    with main_tab1:
        keyword = st.text_input("Hedef Anahtar Kelime", placeholder="Örn: 'unity oyun yapımı'", key="main_keyword_input")
        col1, col2 = st.columns(2)
        with col1:
            target_audience = st.selectbox("Hedef Kitle", ["Genel, Blogcular veya Pazarlamacılar", "Teknoloji Meraklıları", "E-Ticaret"])
        with col2:
            language = st.selectbox("Dil", ["Türkçe", "İngilizce", "Almanca"])

        if st.button("Tam SEO Özetini Yürütün ve Üretin"):
            if not keyword:
                st.warning("Lütfen bir anahtar kelime girin!")
            elif kalan_kredi <= 0:
                st.error("🚨 Krediniz bitmiştir!")
            else:
                with st.spinner("FluxBrief hem Google SERP'i kazıyor hem de Yapay Zeka analizi yapıyor..."):
                    try:
                        live_serp_data = get_live_competitors(keyword, language)
                        
                        url = "https://flux-api-service.onrender.com/api/v1/generate-brief"
                        payload = {"keyword": keyword, "language": language, "target_audience": target_audience}
                        response = requests.post(url, json=payload, timeout=120)
                        
                        if response.status_code == 200:
                            json_data = response.json()
                            json_data["live_serp"] = live_serp_data
                            
                            st.session_state.api_data = json_data
                            st.session_state.current_keyword = keyword
                            
                            save_report_to_db(st.session_state.user.id, keyword, target_audience, language, json_data)
                            decrease_credit(st.session_state.user, kalan_kredi)
                            
                            st.success("Canlı Veriler ve Yapay Zeka Analizi Tamamlandı!")
                            st.rerun()
                        else:
                            st.error(f"API Hatası (Kod: {response.status_code})")
                    except Exception as e:
                        st.error(f"Bağlantı Hatası: {e}")

        if st.session_state.api_data:
            st.write("---")
            st.subheader(f"📋 Üretilen Profesyonel SEO Özeti: {st.session_state.current_keyword}")
            
            if "live_serp" in st.session_state.api_data and st.session_state.api_data["live_serp"]:
                st.markdown("### 🌐 Google Canlı Sıralama Verileri (İlk 5 Rakip)")
                st.dataframe(st.session_state.api_data["live_serp"], use_container_width=True)
                st.write("")

            for baslik, icerik in st.session_state.api_data.items():
                if baslik == "live_serp":
                    continue
                st.markdown(f"""
                    <div class="seo-card">
                        <div class="card-title">💡 {baslik.replace('_', ' ').upper()}</div>
                        <div style="color: #e0e0e0; font-size: 15px; line-height: 1.6;">{str(icerik)}</div>
                    </div>
                """, unsafe_allow_html=True)
                
            try:
                comp_data = st.session_state.api_data.get("live_serp", None)
                pdf_data = generate_pdf(st.session_state.api_data, st.session_state.current_keyword, competitors=comp_data)
                st.download_button(
                    label="📥 Canlı Verili Raporu PDF Olarak İndir",
                    data=pdf_data,
                    file_name=f"fluxbrief_{st.session_state.current_keyword.replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    key="download_btn_new"
                )
            except Exception as pdf_err:
                st.error(f"PDF Hazırlanırken bir hata oluştu: {pdf_err}")

    # --- GEÇMİŞ RAPORLARIM ---
    with main_tab2:
        st.subheader("📚 Daha Önce Ürettiğiniz Raporlar")
        try:
            reports_res = supabase.table("seo_raporlari").select("*").order("created_at", desc=True).execute()
            gemi_raporlar = reports_res.data
            
            if not gemi_raporlar:
                st.info("Henüz geçmiş bir raporunuz bulunmuyor.")
            else:
                for rep in gemi_raporlar:
                    with st.expander(f"🔍 {rep['keyword'].upper()} ({rep['created_at'][:10]})"):
                        st.write(f"**Hedef Kitle:** {rep['target_audience']} | **Dil:** {rep['language']}")
                        st.write("---")
                        
                        r_data = rep['report_data']
                        
                        if "live_serp" in r_data and r_data["live_serp"]:
                            st.write("**Arşivlenmiş Rakip Verileri:**")
                            st.dataframe(r_data["live_serp"], use_container_width=True)
                            st.write("")
                            
                        for b, i in r_data.items():
                            if b == "live_serp":
                                continue
                            st.markdown(f"**💡 {b.replace('_', ' ').upper()}**")
                            st.write(str(i))
                            st.write("")
                            
                        try:
                            old_comp_data = r_data.get("live_serp", None)
                            old_pdf_data = generate_pdf(r_data, rep['keyword'], competitors=old_comp_data)
                            st.download_button(
                                label=f"📥 {rep['keyword']} Raporunu İndir",
                                data=old_pdf_data,
                                file_name=f"fluxbrief_{rep['keyword'].replace(' ', '_')}.pdf",
                                mime="application/pdf",
                                key=f"dl_{rep['id']}"
                            )
                        except Exception as old_pdf_err:
                            st.write(f"PDF oluşturulamadı: {old_pdf_err}")
        except Exception as db_err:
            st.error(f"Geçmiş raporlar yüklenirken hata oluştu: {db_err}")