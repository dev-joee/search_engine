# -*- coding: utf-8 -*-
"""
upload_hive.py - Data Uploader to Hive
يقرأ مخرجات هادوب ويرفعها إلى قاعدة بيانات Hive
"""

import os
import sys
from pyhive import hive

# مسار ملف مخرجات هادوب
HADOOP_OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "part-r-00000")

def upload_data():
    if not os.path.exists(HADOOP_OUTPUT_FILE):
        print(f"Error: {HADOOP_OUTPUT_FILE} not found!")
        print("Please place your Hadoop output file in the backend/ folder.")
        return

    try:
        # الاتصال بـ HiveServer2
        print("Connecting to HiveServer2...")
        conn = hive.Connection(host="localhost", port=10000, username="hadoop")
        cursor = conn.cursor()

        # إنشاء قاعدة البيانات والجدول إذا لم يكونا موجودين
        print("Initializing database and table...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS search_engine_db")
        cursor.execute("USE search_engine_db")
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inverted_index (
                word STRING,
                url STRING,
                frequency INT
            )
            ROW FORMAT DELIMITED
            FIELDS TERMINATED BY '\t'
            LINES TERMINATED BY '\n'
            STORED AS TEXTFILE
        """)

        # تفريغ الجدول قبل رفع البيانات الجديدة (اختياري)
        # cursor.execute("TRUNCATE TABLE inverted_index")

        # قراءة ومعالجة الملف
        print(f"Reading data from {HADOOP_OUTPUT_FILE}...")
        
        batch = []
        row_count = 0
        
        with open(HADOOP_OUTPUT_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                # التنسيق المتوقع: word\turl1:freq1,url2:freq2,...
                try:
                    word, data = line.split('\t')
                    entries = data.split(',')
                    
                    for entry in entries:
                        if ':' in entry:
                            url, freq = entry.rsplit(':', 1)
                            # تجهيز البيانات للإدخال
                            batch.append((word, url, int(freq)))
                            row_count += 1
                            
                            # إدخال البيانات في دفعات (Batches) لتسريع العملية
                            if len(batch) >= 500:
                                insert_batch(cursor, batch)
                                batch = []
                                if row_count % 1000 == 0:
                                    print(f"Progress: {row_count} rows processed...")
                except Exception as e:
                    print(f"Skipping line due to error: {line} | Error: {e}")

        # إدخال الدفعة الأخيرة
        if batch:
            insert_batch(cursor, batch)

        print(f"Done! Successfully uploaded {row_count} rows.")
        
    except Exception as e:
        print(f"Fatal Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def insert_batch(cursor, batch):
    """
    مساعد لإدخال دفعة من البيانات في Hive
    """
    values = ", ".join([f"('{w}', '{u}', {f})" for w, u, f in batch])
    cursor.execute(f"INSERT INTO TABLE inverted_index VALUES {values}")

if __name__ == "__main__":
    upload_data()
