import mysql.connector

def get_db_connection():
    """إنشاء اتصال بقاعدة البيانات - تأكدي من كتابة الباسورد صح"""
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="zozo.123", 
        database="saha_ai_db"
    )

def get_patient_history(patient_id):
    """جلب بيانات المريض والتاريخ الطبي والقراءات الأخيرة"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM patients WHERE id = %s"
        cursor.execute(query, (patient_id,))
        patient = cursor.fetchone()
        
        conn.close()
        
        if patient:
            history = (f"المريض {patient['name']}، عمره {patient['age']} عاماً. "
                       f"يعاني من {patient['chronic_diseases']}. ")
            
            # إضافة بيانات القراءات الأخيرة للسياق
            if patient.get('last_sugar_reading') or patient.get('last_pressure_reading'):
                history += "القراءات الأخيرة: "
                if patient.get('last_sugar_reading'):
                    history += f"السكر ({patient['last_sugar_reading']}). "
                if patient.get('last_pressure_reading'):
                    history += f"الضغط ({patient['last_pressure_reading']})."
            
            # بنرجع الـ history واسم المريض عشان الـ AI ينادي عليه
            return history, patient['name']
        return "", "يا فندم"
    except Exception as e:
        print(f"Error fetching patient history: {e}")
        return "", "يا فندم"

def update_vitals(patient_id, sugar=None, pressure=None):
    """تحديث القراءات مع ضمان الحفظ الفوري"""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # مراجعة القيم اللي واصلة للدالة في الـ Terminal
        print(f"--- محاولة تحديث: ID={patient_id}, Sugar={sugar}, Pressure={pressure} ---")
        
        if sugar and pressure:
            query = "UPDATE patients SET last_sugar_reading = %s, last_pressure_reading = %s WHERE id = %s"
            cursor.execute(query, (str(sugar), str(pressure), patient_id))
        elif sugar:
            query = "UPDATE patients SET last_sugar_reading = %s WHERE id = %s"
            cursor.execute(query, (str(sugar), patient_id))
        elif pressure:
            query = "UPDATE patients SET last_pressure_reading = %s WHERE id = %s"
            cursor.execute(query, (str(pressure), patient_id))
            
        conn.commit() # الحفظ النهائي
        
        # التأكد من عدد الصفوف اللي اتعدلت (لو 1 يبقى نجح فعلاً)
        if cursor.rowcount > 0:
            print(f"✅ تم تعديل {cursor.rowcount} صف في MySQL بنجاح.")
            return True
        else:
            print("⚠️ تحذير: لم يتم العثور على مريض بهذا الـ ID أو لم تتغير القيمة.")
            return False

    except Exception as e:
        print(f"❌ خطأ أثناء التحديث: {e}")
        return False
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()