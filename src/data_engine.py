import pandas as pd

# 1. تحميل البيانات
# تأكد من وضع الملف في مجلد اسمه data بجانب الكود
df = pd.read_csv('data/dataset.csv')

# 2. تنظيف البيانات (إزالة الفراغات الزائدة)
for col in df.columns:
    df[col] = df[col].str.replace('_', ' ').str.strip()

# 3. تجميع الأعراض في نص واحد لكل صف
# سنقوم بجمع كل الأعراض (Symptom_1, Symptom_2, إلخ) في عمود واحد
cols = [c for c in df.columns if 'Symptom' in c]
df['combined_symptoms'] = df[cols].apply(lambda x: ', '.join(x.dropna().astype(str)), axis=1)

# 4. إنشاء النص النهائي الذي سيتعلمه الذكاء الاصطناعي
df['final_text'] = "Illness: " + df['Disease'] + " | Associated symptoms: " + df['combined_symptoms']

# 5. حفظ البيانات المعالجة
df[['Disease', 'final_text']].to_csv('data/processed_data.csv', index=False)

print("✅ The data has been processed effectively! The new file is ready. data/processed_data.csv")
print(df['final_text'].head())