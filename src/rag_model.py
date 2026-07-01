import chromadb
import mysql.connector
import re  # مكتبة استخراج الأرقام من النصوص
from groq import Groq
from config import GROQ_API_KEY
# استيراد الدوال من ملف database_manager
from database_manager import get_patient_history, update_vitals 

client = Groq(api_key=GROQ_API_KEY)

# --- 1. دالة استخراج القراءات وتحديث الـ SQL تلقائياً ---
def extract_and_update_vitals(user_query, patient_id):
    updates_made = []
    
    # 1. البحث عن رقم السكر (لقط أي رقم لو فيه كلمة سكر)
    if any(key in user_query for key in ['سكر', 'سكري', 'السكر']):
        sugar_match = re.search(r'(\d+)', user_query)
        if sugar_match:
            sugar_val = sugar_match.group(1)
            # التأكد من استدعاء الدالة وتمرير القيمة
            if update_vitals(patient_id, sugar=sugar_val):
                updates_made.append(f"السكر ({sugar_val})")

    # 2. البحث عن نمط الضغط (رقم/رقم) - ده اللي كان محتاج تظبيط
    pressure_match = re.search(r'(\d{2,3}/\d{2,3})', user_query)
    if pressure_match:
        pressure_val = pressure_match.group(1) # هنا بياخد الـ 130/70 كاملة
        if update_vitals(patient_id, pressure=pressure_val):
            updates_made.append(f"الضغط ({pressure_val})")
            
    return updates_made

# --- 2. الدالة الأساسية للرد ---
def get_saha_response(user_query, patient_id=2):
    try:
        # أ - تحديث البيانات تلقائياً في SQL لو المريض ذكر أرقام
        vitals_updated = extract_and_update_vitals(user_query, patient_id)

        # ب - البحث في ChromaDB (الذاكرة الطبية - RAG)
        chroma_client = chromadb.PersistentClient(path="./medical_vector_db")
        collection = chroma_client.get_or_create_collection(name="saha_knowledge")
        results = collection.query(query_texts=[user_query], n_results=2)
        medical_context = "\n".join(results['documents'][0]) if results['documents'] else "لا توجد بيانات طبية كافية."

        # ج - جلب التاريخ الشخصي (المُحدث) من SQL
        personal_history, patient_name = get_patient_history(patient_id)

        # د - الـ Instruction المدمج والقوي
        system_instruction = f"""
أنت "صحة AI"، مساعد طبي ذكي جداً وحنون.

قواعد التفكير والرد (ممنوع مخالفتها):
1. اللغة: استخدم العامية المصرية المهذبة فقط (يا حاج، يا فندم). ممنوع استخدام فصحى ثقيلة.
2. التحليل الفوري: 
   - (دوخة + زغللة + سخونية) = اشتباه ضغط أو التهاب. وجهه فوراً لـ "طبيب باطنة" أو "مخ وأعصاب".
   - (صداع + زغللة) = نبهه فوراً لقياس الضغط.
3. التعامل مع البيانات الحيوية:
   - لو المريض قالك "قراءة" جديدة (سكر أو ضغط)، طمنه واشكره إن سجلها.
   - السكر الطبيعي: (صايم 70-100، فاطر لحد 140). الضغط الطبيعي: (120/80).
   - إذا كانت القراءة عالية، اربطها بالأعراض (مثلاً: الصداع بسبب الضغط العالي).
4. طلب الممرض: إذا طلب (قياس، حقنة، جرح) قل له فوراً: "يا فندم اضغط على زر طلب ممرض منزلي حالاً وهيكون عندك".
5. الإسعاف: أي ألم في الصدر أو نهجان = "اطلب إسعاف فوراً".
6. ممنوع التكرار: لا تكرر عَرَضاً ذكره المريض، ولا تقل جمل مثل "سؤال ذكي".

تذكر: أنت تطبيق عملي، هدفك توجيه المريض للزر الصح.
"""

        # هـ - بناء الرسايل
        messages = [{"role": "system", "content": system_instruction}]

        # و - إضافة سياق المريض الشخصي
        patient_context = f"أنت الآن تتحدث مع: {patient_name}.\nتاريخه المرضي وقراءاته الأخيرة: {personal_history}."
        
        if vitals_updated:
            patient_context += (
                f"\n(ملاحظة سرية لك: لقد قمت بتحديث {', '.join(vitals_updated)} في ملفه الطبي الآن. "
                "لا تقل للمريض 'لقد حدثت قاعدة البيانات'، بل قل له 'سجلت عندي القراءة الجديدة' "
                "أو 'أنا متابع معاك وسجلت إن الضغط دلوقتي كذا' بلهجة حنونة)."
            )

        messages.append({"role": "system", "content": patient_context})

        # ز - إضافة السؤال وسياق الـ RAG
        messages.append({
            "role": "user", 
            "content": f"المعلومات الطبية المساعدة: {medical_context}\n\nسؤال المريض: {user_query}"
        })

        # ح - طلب الرد من Groq
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.5
        )
        
        return response.choices[0].message.content

    except Exception as e:
        return f"يا والدي، ثواني وبكون معاك.. (السبب: {str(e)})"

# --- 3. تشغيل النظام للاختبار ---
if __name__ == "__main__":
    print("🏥 نظام SAHA AI الذكي (تحديث تلقائي + SQL + RAG) جاهز..")
    # اختبار مع مريض ID = 1 (الحاج محمد)
    test_query = input("أهلاً بك، حاسس بإيه النهاردة؟ ")
    print("-" * 30)
    print(get_saha_response(test_query, patient_id=1))