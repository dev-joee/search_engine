# -*- coding: utf-8 -*-
"""
app.py - FastAPI Backend for SearchX
يتصل بقاعدة بيانات Hive ويقوم بالبحث عن الكلمات المفتاحية
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pyhive import hive
import uvicorn
import os

app = FastAPI(title="SearchX API")

# إعدادات CORS للسماح لجميع النطاقات بالوصول إلى الـ API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# إعدادات الاتصال بـ Hive
HIVE_HOST = os.getenv("HIVE_HOST", "localhost")
HIVE_PORT = int(os.getenv("HIVE_PORT", "10000"))
HIVE_USER = os.getenv("HIVE_USER", "joe")
HIVE_DB   = os.getenv("HIVE_DB",   "search_engine")

# دالة للاتصال بـ HiveServer2
def get_hive_connection():
    try:
        conn = hive.Connection(
            host=HIVE_HOST,
            port=HIVE_PORT,
            username=HIVE_USER,
            database=HIVE_DB,
            auth="CUSTOM",
            password="joe",
        )
        return conn
    except Exception as e:
        print(f"Hive Connection Error: {e}")
        return None

@app.get("/health")
async def health_check():
    """
    نقطة فحص حالة الاتصال بـ Hive
    """
    conn = get_hive_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            return {"status": "ok", "hive": "connected", "database": HIVE_DB}
        except Exception as e:
            return {"status": "error", "hive": "query_failed", "detail": str(e)}
        finally:
            conn.close()
    return {"status": "error", "hive": "unavailable"}

def sanitize_word(word: str) -> str:
    """
    تنظيف الكلمة قبل استخدامها في الـ query لمنع SQL injection
    """
    return word.replace("'", "").replace(";", "").replace("--", "").strip().lower()

@app.get("/search")
async def search(q: str = Query(None)):
    """
    البحث عن الكلمات في الفهرس المقلوب (Inverted Index)
    """
    if not q:
        return []

    # تنظيف وتجزئة البحث إلى كلمات
    words = [sanitize_word(w) for w in q.strip().split()]
    words = [w for w in words if w]
    if not words:
        return []

    conn = get_hive_connection()
    if not conn:
        raise HTTPException(status_code=503, detail="HiveServer2 is not running")

    cursor = conn.cursor()

    try:
        if len(words) == 1:
            # حالة البحث عن كلمة واحدة
            query = f"""
                SELECT url, freq
                FROM inverted_index
                WHERE word = '{words[0]}'
                ORDER BY freq DESC
                LIMIT 50
            """
            cursor.execute(query)
            results = [
                {"url": row[0], "frequency": row[1], "snippet": ""}
                for row in cursor.fetchall()
            ]
            return results

        # حالة البحث عن عدة كلمات (Intersection)
        word_results = []
        for word in words:
            cursor.execute(
                f"SELECT url, freq FROM inverted_index WHERE word = '{word}'"
            )
            word_results.append({row[0]: row[1] for row in cursor.fetchall()})

        if not word_results or any(len(r) == 0 for r in word_results):
            return []

        # إيجاد التقاطع (URLs الموجودة في جميع الكلمات)
        common_urls = set(word_results[0].keys())
        for res in word_results[1:]:
            common_urls.intersection_update(res.keys())

        # حساب مجموع التكرار لكل URL مشترك
        final_results = []
        for url in common_urls:
            total_freq = sum(res[url] for res in word_results)
            final_results.append(
                {"url": url, "frequency": total_freq, "snippet": ""}
            )

        # ترتيب النتائج حسب التكرار الأكبر
        final_results.sort(key=lambda x: x["frequency"], reverse=True)
        return final_results[:50]

    except Exception as e:
        print(f"Query Error: {e}")
        raise HTTPException(status_code=500, detail=f"Hive query error: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)
