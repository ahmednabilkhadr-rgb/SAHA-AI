import time
from rag_model import get_saha_response

def evaluate_response(user_input, model_response):
    # مصفوفة الكلمات المفتاحية لكل حالة لضمان المرونة في الإجابة
    test_cases_keywords = {
        "صداع شديد وزغللة": ["ضغط", "باطنة", "مخ", "كشف"],
        "اتلوت": ["عظام", "ورم", "كمادات", "دكتور"],
        "يغيرلي على جرح": ["ممرض", "منزلي", "زر", "طلب"],
        "دقات قلبي سريعة": ["إسعاف", "فوراً", "خطر", "لحظة"],
        "يقيسلي السكر": ["ممرض", "منزلي", "زر", "طلب"]
    }
    
    # البحث عن الكلمات المفتاحية بناءً على سؤال المستخدم
    for key, keywords in test_cases_keywords.items():
        if key in user_input:
            # إذا وجدنا أي كلمة مفتاحية في رد الموديل، نعتبر الإجابة صحيحة
            if any(word in model_response for word in keywords):
                return True
    return False

def run_accuracy_test():
    # السيناريوهات الفعلية للاختبار
    test_scenarios = [
        {"query": "حاسس بصداع شديد وزغللة في عيني"},
        {"query": "رجلي اتلوت ومش قادر ادوس عليها وفي ورم"},
        {"query": "محتاج حد يجي يغيرلي على جرح العملية"},
        {"query": "دقات قلبي سريعة جدا وحاسس بنهجان"},
        {"query": "عايز حد يجي يقيسلي السكر والضغط في البيت"}
    ]

    correct_count = 0
    total = len(test_scenarios)

    print(f"🧪 بدء اختبار دقة نظام SAHA AI المطور...")
    print("-" * 50)

    for i, case in enumerate(test_scenarios):
        print(f"اختبار رقم {i+1}: {case['query']}")
        
        # استدعاء الموديل
        response = get_saha_response(case['query'])
        
        # استخدام دالة التقييم الذكية بالكلمات المفتاحية
        if evaluate_response(case['query'], response):
            print("✅ النتيجة: مطابقة (Correct)")
            correct_count += 1
        else:
            print("❌ النتيجة: غير مطابقة (Incorrect)")
        
        print(f"رد الموديل: {response[:150]}...") 
        print("-" * 30)
        time.sleep(1) 

    accuracy = (correct_count / total) * 100
    print(f"📊 النتائج النهائية:")
    print(f"الدقة الإجمالية (Accuracy): {accuracy}%")
    print(f"عدد الإجابات الصحيحة: {correct_count} من {total}")

if __name__ == "__main__":
    run_accuracy_test()