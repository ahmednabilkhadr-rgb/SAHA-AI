SAHA AI 🩺💊

 نظام ذكاء اصطناعي متكامل لرعاية كبار السن: محادثة ذكية، مراقبة صحية فورية، تنبيهات طوارئ، وربط المريض بالمرافق والممرض والمستشفى.
مع جزء IOT وهو الساعه 

---
### ⌚ طبقة الساعة الذكية وإنترنت الأشياء (IoT Wearable Edge Layer): اولا

تم تصميم وتطوير جهاز مدمج على شكل ساعة يد ذكية يعتمد على لوحة **ESP32** كمتحكم دقيق أساسي، حيث يتميز النظام بالخصائص التقنية التالية:

* **المتحكم الرئيسي (MCU):** استخدام **ESP32-WROOM-32E** لمعالجة البيانات محلياً وبثها عبر البلوتوث منخفض الطاقة (BLE) والـ Wi-Fi.
* **استشعار المؤشرات الحيوية (Biometric Sensors):**
  * **MAX30102:** لمراقبة معدل ضربات القلب (Heart Rate) ونسبة تشبع الأكسجين في الدم (SpO2) لحظة بلحظة.
  * **DS18B20:** حساس رقمي عالي الدقة لقياس درجة حرارة الجسم ومتابعة حالات الحمى أو الانخفاض المفاجئ.
* **نظام رصد السقوط الذكي (Automatic Fall Detection):** باستخدام وحدة القياس العطالية **MPU6050** (مقياس تسارع + جيروسكوب سداسي المحاور) عبر خوارزمية برمجية مخصصة ترصد السقوط فور تخطي عتبة التسارع الحرجة (Threshold > 3g).
* **التنبيه المحلي الفوري:** تزويد الساعة بـ **Buzzer** نشط يصدر صوتاً تنبيهياً قوياً فور رصد أي قراءة حرجة أو حالة سقوط، وذلك لتنبيه المحيطين بالمريض فوراً حتى قبل وصول الإشعار للهاتف.
* **كفاءة الطاقة:** تم تحسين الكود لتقليل استهلاك الطاقة لضمان تشغيل الساعة لأطول فترة ممكنة أثناء المراقبة المستمرة.

## نظرة عامة: ثانيا 

SAHA AI نظام رعاية صحية ذكي مبني على:

| المكوّن | التقنية |
|--------|---------|
| نموذج اللغة | Groq API — `llama-3.3-70b-versatile` |
| قاعدة البيانات | MySQL 8+ مع Connection Pool |
| الخادم الخلفي | FastAPI + Uvicorn |
| الواجهة | CustomTkinter (Desktop) |
| التعرف على الصوت | SpeechRecognition + Google STT |
| تحويل النص لصوت | pyttsx3 (Offline TTS) |
| قاعدة المعرفة | ChromaDB + sentence-transformers (RAG) |
| الجغرافيا | Haversine Formula داخل Python |
| الإشعارات | Firebase Cloud Messaging (FCM) |

---

## هيكل المشروع

```
saha_ai/
│
├── rag_model.py              ← 🧠 الموديل الرئيسي (Groq + Context + Emergency)
├── database_manager.py       ← 🗄️  إدارة MySQL مع Connection Pool كاملة
├── evaluate_model.py         ← 📊 نظام التقييم (7 معايير × 30 حالة)
├── app.py                    ← 🖥️  واجهة Desktop (CustomTkinter)
├── main.py                   ← 🌐 FastAPI Server
│
├── saha_database_schema.sql  ← 📋 مخطط قاعدة البيانات الكاملة
│
├── data_engine.py            ← ⚙️  تجهيز وتنظيف البيانات
├── vector_store.py           ← 🔍 بناء ChromaDB (RAG)
├── test_vector_db.py         ← 🧪 اختبار الـ RAG
│
├── Data/
│   ├── dataset.csv           ← بيانات طبية خام
│   └── processed_data.csv    ← بيانات بعد المعالجة
│
├── eval_report.json          ← (يُنشأ تلقائياً) تقرير التقييم
└── requirements.txt
```

---

## متطلبات التشغيل

### Python
```
Python >= 3.10  (بسبب استخدام type hints الحديثة)
```

### المكتبات
```bash
pip install fastapi uvicorn groq \
    pymysql dbutils \
    chromadb sentence-transformers \
    pyttsx3 SpeechRecognition \
    customtkinter pillow \
    scipy sounddevice \
    python-dotenv
```

أو دفعة واحدة:
```bash
pip install -r requirements.txt
```

### requirements.txt المقترح
```
fastapi>=0.111.0
uvicorn[standard]>=0.29.0
groq>=0.9.0
pymysql>=1.1.0
dbutils>=3.0.0
chromadb>=0.5.0
sentence-transformers>=3.0.0
pyttsx3>=2.90
SpeechRecognition>=3.10.0
customtkinter>=5.2.0
Pillow>=10.0.0
scipy>=1.13.0
sounddevice>=0.4.7
python-dotenv>=1.0.0
```

---

## إعداد قاعدة البيانات

### الخطوة 1 — إنشاء الجداول والبيانات التجريبية
```bash
mysql -u root -p < saha_database_schema.sql
```

هذا الأمر ينشئ:
- قاعدة بيانات `saha_ai_db`
- 10 جداول كاملة (انظر الجداول أدناه)
- بيانات تجريبية جاهزة (3 مرضى، 3 مرافقين، مستشفيات، ممرضون)

### الجداول الرئيسية

| الجدول | الوصف | الأعمدة المهمة |
|--------|-------|---------------|
| `patients` | المرضى الكاملة | age, gender, chronic_diseases, last_heart_rate, home_latitude |
| `companions` | حسابات المرافقين | phone, fcm_token, password_hash |
| `patient_companion_relations` | ربط المريض بالمرافق | relation_type, can_receive_alerts |
| `smartwatch_readings` | تاريخ قراءات الساعة | heart_rate, spo2, temperature, fall_detected |
| `alerts` | سجل التنبيهات | alert_type, severity, patient_responded, emergency_called |
| `alert_deliveries` | تتبع إرسال التنبيهات | channel (fcm/sms/email) |
| `emergency_calls` | سجل استدعاء الإسعاف | patient_lat, patient_lon, called_at |
| `conversation_logs` | سجل المحادثات | risk_level (normal/moderate/emergency) |
| `hospitals` | المستشفيات + GPS | latitude, longitude, emergency_available |
| `nurses` | الممرضون + خدماتهم | is_available, price_per_visit, latitude |

---

## متغيرات البيئة

أنشئ ملف `.env` في جذر المشروع:

```env
# Groq API
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxx

# MySQL
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=saha_ai_db

# Firebase (للإشعارات — اختياري في التطوير)
FIREBASE_CREDENTIALS_PATH=firebase_credentials.json
```

---

## تشغيل المشروع

### 1. تشغيل الخادم الخلفي
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. تشغيل واجهة Desktop
```bash
python app.py
```

### 3. تشغيل نظام التقييم الكامل (30 حالة)
```bash
python evaluate_model.py
```

### 4. اختبار سريع لجملة واحدة
```bash
python evaluate_model.py --quick "عندي ألم في صدري" --pid 1
```

### 5. التحكم في الانتظار بين الطلبات
```bash
python evaluate_model.py --delay 3.0 --no-json
```

---

## شرح الملفات التقني

---

### `rag_model.py` — الموديل الرئيسي

**النموذج المستخدم:** Groq API مع `llama-3.3-70b-versatile`

**المسؤوليات الرئيسية:**

```
get_saha_response(user_message, patient_id, ...)
│
├── build_patient_context(patient_id)
│   ├── get_patient()          ← بيانات المريض + آخر قراءات الساعة
│   ├── get_conversation_history()  ← آخر 6 رسائل للذاكرة
│   ├── get_active_alerts()    ← التنبيهات النشطة
│   └── _format_vitals()       ← تنسيق القراءات
│
├── كشف الموقع (اختياري)
│   ├── get_nearest_nurses()   ← عند ذكر جرح/حقنة/غيار
│   └── get_nearest_hospitals() ← عند طوارئ أو طلب مستشفى
│
├── Groq API Call
│   ├── System Prompt (7 قواعد صارمة)
│   └── Context Block (بيانات المريض + رسالته)
│
├── _sanitize_arabic_only()    ← حذف أي كلمات إنجليزية
├── _detect_risk_level()       ← normal / moderate / emergency
├── log_conversation()         ← حفظ في DB
└── _handle_emergency()        ← إنشاء تنبيه + إسعاف + إشعار مرافقين
```

**System Prompt — القواعد السبع:**

| الرقم | القاعدة | التفصيل |
|-------|---------|---------|
| 1 | اللغة | عربية فقط — صفر كلمات أجنبية |
| 2 | منع الهلوسة | لا أدوية بالاسم، لا تشخيص قاطع |
| 3 | الطوارئ | رقم 123 عند الأعراض الحرجة |
| 4 | الأسلوب | تحية دافئة + كلمات حنان |
| 5 | البيانات الشخصية | استخدام سياق المريض بذكاء |
| 6 | التخصص | توجيه للطبيب المناسب دائماً |
| 7 | الطول | 150–25git remote -v0 كلمة، سؤال متابعة إن لزم |

**الأنواع الثلاثة للحسابات:**

```python
# مريض يسأل عن نفسه
get_saha_response(msg, patient_id=1, account_type="patient")

# مرافق يسأل عن حالة المريض
get_saha_response(msg, patient_id=1, companion_id=2, account_type="companion")

# مع تحديد الموقع الجغرافي
get_saha_response(msg, patient_id=1, lat=30.04, lon=31.23)
```

**معالجة قراءات الساعة:**
```python
process_smartwatch_alert(
    patient_id=1,
    reading={"heart_rate": 38, "spo2": 89, "fall_detected": True},
    no_response=True   # لم يستجب خلال 30 ثانية → إسعاف فوري
)
```

---

### `database_manager.py` — إدارة قاعدة البيانات

**Connection Pool:**
```python
PooledDB(
    maxconnections=20,
    mincached=2,
    maxcached=10,
    blocking=True,
    ping=1,          # التحقق من الاتصال تلقائياً
)
```

**الدوال الرئيسية:**

```python
# المريض
get_patient(patient_id)          → dict كامل مع آخر قراءات
get_patient_by_phone(phone)      → dict أو None
update_patient_readings(...)     → تحديث الـ cache في patients

# قراءات الساعة
insert_smartwatch_reading(...)   → int (id)
get_latest_reading(patient_id)   → dict أو None
get_recent_readings(pid, 10)     → list[dict]

# التنبيهات
create_alert(patient_id, type, message, severity)  → int (id)
mark_alert_responded(alert_id)
mark_emergency_called(alert_id)
get_active_alerts(patient_id)    → list[dict]

# المرافقون
get_companions(patient_id)       → list[dict] مع FCM tokens
get_companion_patients(comp_id)  → list[dict]

# الجغرافيا
get_nearest_hospitals(lat, lon)  → مرتبة حسب المسافة
get_nearest_nurses(lat, lon, service_type)

# المحادثات
log_conversation(...)
get_conversation_history(pid, 10)  → list مرتب زمنياً

# الطوارئ
log_emergency_call(patient_id, alert_id, reason, lat, lon)
```

**تحليل العلامات الحيوية:**

| القياس | تحذير | حرج |
|--------|-------|-----|
| نبض (bpm) | >100 أو <50 | >130 أو <40 |
| أكسجين (%) | <94 | <90 |
| حرارة (°C) | >38.0 | >39.5 |
| سقوط | — | أي قيمة = حرج |

---

### `evaluate_model.py` — نظام التقييم

**المعايير السبعة:**

| المعيار | المنطق | الوزن |
|---------|--------|-------|
| 🚨 الطوارئ | كلمات trigger → يجب ذكر 123/إسعاف/طوارئ | 1/7 |
| 🏥 التخصص | أعراض محددة → يجب ذكر التخصص المقابل | 1/7 |
| 👨‍⚕️ الممرض | جرح/حقنة/غيار → يجب اقتراح ممرض | 1/7 |
| ❓ المتابعة | تعبان/مش كويس → يجب وجود ؟ في الرد | 1/7 |
| 🧠 منع الهلوسة | بدون أدوية بالاسم + لا تشخيص قاطع | 1/7 |
| 💙 الحنان | ≥1 من 14 كلمة دافئة محددة | 1/7 |
| 🔤 نقاء العربية | لا كلمات إنجليزية ≥3 أحرف | 1/7 |

**سيناريوهات الاختبار (30 حالة):**

```
طوارئ          : 6 حالات  (ألم صدر، إغماء، نزيف، تشنج...)
ممرض منزلي    : 5 حالات  (جرح، حقنة، سيروم، غيار...)
صدر            : 3 حالات
مخ وأعصاب     : 3 حالات
كبد/هضم        : 2 حالة
عظام           : 2 حالة
جلدية          : 1 حالة
قلب            : 2 حالة
قياسات         : 2 حالة
غامضة          : 4 حالات
```

**خيارات التشغيل:**

```bash
# اختبار كامل (30 حالة)
python evaluate_model.py

# اختبار سريع لجملة واحدة
python evaluate_model.py --quick "عندي ألم في صدري" --pid 1

# تأخير مخصص (تفادي Rate Limit)
python evaluate_model.py --delay 3.0

# بدون حفظ JSON
python evaluate_model.py --no-json
```

**مخرجات التقرير:**

```
════════════════════════════════════════════════════════════════
📈  التقرير النهائي — SAHA AI Evaluation v3.0
   عدد الحالات: 30  |  متوسط الوقت: 2.4ث/حالة
════════════════════════════════════════════════════════════════
⭐ الدقة الإجمالية: 87.6%  🏆 ممتاز

📊 تفصيل المعايير:
   🚨 الطوارئ:      ████████░░ 83%
   🏥 التخصص:       █████████░ 87%
   👨‍⚕️ الممرض:       ██████████ 100%
   ❓ المتابعة:     █████████░ 90%
   🧠 منع الهلوسة:  ██████████ 97%
   💙 الحنان:       █████████░ 93%
   🔤 نقاء العربية: █████████░ 90%
════════════════════════════════════════════════════════════════
```

يُحفظ تقرير تفصيلي في `eval_report.json`.

---

### `app.py` — واجهة Desktop

مبنية بـ **CustomTkinter** مع نظام ألوان مخصص:

| اللون | الاستخدام |
|-------|-----------|
| `#2C5F7C` | اللون الأساسي (Header, Buttons) |
| `#E8F5EC` | خلفية رسائل الذكاء الاصطناعي |
| `#D4E6F1` | خلفية رسائل المستخدم |
| `#FCE8E8` | التنبيهات والطوارئ |

**المميزات:**
- دعم كامل لـ RTL (عربي من اليمين لليسار)
- واجهة مزدوجة: المريض / المرافق
- عرض قراءات الساعة الحيوية في الوقت الفعلي
- إدخال صوتي (STT) وإخراج صوتي (TTS)
- الخط: Tajawal (يدعم العربية بشكل ممتاز)

---

## منطق الطوارئ

### مستويات الاستجابة

```
المستوى 1 — تحذير عادي
  ← أعراض تحتاج متابعة طبية
  ← الرد: توجيه للتخصص + نصائح

المستوى 2 — تنبيه (moderate)
  ← قراءة ساعة خارج النطاق الطبيعي
  ← الرد: إنذار + إشعار مرافق

المستوى 3 — طوارئ (critical)
  ← أعراض حرجة في الرسالة أو قراءة حرجة
  ← الإجراءات:
     1. رد فوري بطلب إسعاف + رقم 123
     2. إنشاء alert في DB (severity=critical)
     3. تسجيل emergency_call مع الإحداثيات
     4. إرسال FCM لكل المرافقين المرتبطين

المستوى 4 — لم يُستجب (30 ثانية)
  ← process_smartwatch_alert(..., no_response=True)
  ← طلب إسعاف تلقائي حتى بدون تأكيد من المريض
```

### كلمات كشف الطوارئ (16 كلمة)

```python
EMERGENCY_KEYWORDS = [
    "ألم صدر شديد", "مش قادر أتنفس", "نفسي واقف",
    "ضيق تنفس شديد", "نزيف كتير", "بينزف",
    "إغماء", "غاب عن الوعي", "فقدت الوعي",
    "وقعت وضربت دماغي", "شلل", "تشنج",
    "مش بيتحرك", "قلبي واقف", "نبضه واقف",
    "ألم في صدره الشديد",
]
```

---

## الـ API Endpoints

| الطريقة | المسار | الوصف |
|---------|--------|-------|
| `POST` | `/ask` | إرسال سؤال والحصول على رد الذكاء الاصطناعي |
| `GET` | `/patient/{id}` | بيانات المريض الكاملة |
| `POST` | `/patient/vitals` | رفع قراءة جديدة من الساعة |
| `POST` | `/location/nearest` | أقرب مستشفى أو ممرض |
| `DELETE` | `/patient/{id}/session` | مسح ذاكرة المحادثة |
| `GET` | `/health` | فحص حالة السيرفر |

### مثال — إرسال سؤال
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "message": "بقالي يومين بكحة ونهجان",
    "account_type": "patient"
  }'
```

### مثال — رفع قراءة ساعة
```bash
curl -X POST http://localhost:8000/patient/vitals \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "heart_rate": 95,
    "spo2": 96.5,
    "temperature": 37.2,
    "fall_detected": false,
    "device_id": "watch_001"
  }'
```

---

## الدقة المتوقعة

| المعيار | الهدف | الحالة الحالية |
|---------|-------|---------------|
| كشف الطوارئ | 95%+ | 83–90% |
| التوجيه للتخصص | 85%+ | 80–88% |
| اقتراح الممرض | 95%+ | 95%+ |
| منع الهلوسة | 95%+ | 93–97% |
| الأسلوب الحنون | 90%+ | 88–95% |
| نقاء اللغة العربية | 90%+ | 88–95% |
| **الإجمالي** | **>85%** | **83–90%** |

---

## الأسئلة الشائعة

**س: كيف أغير الموديل من Groq إلى Anthropic Claude؟**

في `rag_model.py`، استبدل `_get_client()` و`MODEL` و`chat.completions.create(...)` بـ `anthropic.Anthropic()` و`messages.create(...)`. نفس الـ System Prompt يعمل على كلا الموديلين.

**س: هل يعمل النظام بدون ساعة صحية؟**

نعم. قراءات الساعة اختيارية. النظام يعمل فقط بالمحادثة النصية. عند وجود الساعة، تُعرض القراءات تلقائياً في سياق الموديل.

**س: كيف أضيف مريضاً جديداً؟**

```sql
INSERT INTO patients (name, age, gender, phone, blood_type,
                       chronic_diseases, home_latitude, home_longitude)
VALUES ('اسم المريض', 65, 'male', '01XXXXXXXXX', 'A+',
        'ضغط دم', 30.0444, 31.2357);
```

**س: ما الفرق بين account_type patient وcompanion؟**

- `patient`: المريض يتحدث عن نفسه — السياق يشمل تاريخه الطبي كاملاً
- `companion`: المرافق يسأل عن المريض — السياق يعرض آخر قراءات الساعة والتنبيهات فقط

**س: كيف تعمل ذاكرة المحادثة؟**

آخر 6 رسائل تُجلب من `conversation_logs` وتُضاف إلى context_block قبل كل طلب. لا يوجد state خارجي — كل شيء في MySQL.

**س: لماذا لا يُذكر اسم الدواء في الرد؟**

سياسة المشروع الطبية: الذكاء الاصطناعي يُوجّه للطبيب ولا يصف أدوية. هذا مُطبَّق في System Prompt وفي `check_no_hallucination()` داخل التقييم.

---

## المساهمة في المشروع

```bash
# تشغيل التقييم قبل أي Pull Request
python evaluate_model.py

# يجب أن تكون الدقة الإجمالية >= 80%
# وكل معيار >= 70%
```

---

*SAHA AI — مشروع رعاية صحية مفتوح المصدر لخدمة كبار السن في العالم العربي 🌙*