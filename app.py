import streamlit as st
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from imblearn.over_sampling import SMOTE

# --- 1. إعداد الصفحة ---
st.set_page_config(page_title="كشف الاحتيال البنكي", page_icon="🏦", layout="wide")
st.title("🏦 نظام كشف الاحتيال في البطاقات الائتمانية")
st.markdown("### باستخدام نموذج Random Forest - الأفضل بنسبة دقة 99.94%")
st.markdown("---")

# --- 2. تدريب النموذج (مرة واحدة فقط) ---
@st.cache_resource
def train_model():
    df = pd.read_csv('creditcard.csv', sep=';')
    X = df.drop('Class', axis=1)
    y = df['Class']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    
    sm = SMOTE(random_state=42)
    X_train_res, y_train_res = sm.fit_resample(X_train_scaled, y_train)
    
    model = RandomForestClassifier(n_estimators=30, random_state=42, n_jobs=-1)
    model.fit(X_train_res, y_train_res)
    return model, scaler, X.columns.tolist()

with st.spinner('جاري تدريب النموذج... انتظر 30 ثانية...'):
    model, scaler, feature_names = train_model()
st.success("✅ النموذج جاهز!")

# --- 3. واجهة الإدخال ---
st.subheader("📝 أدخل بيانات العملية الجديدة:")

# نقسم الشاشة لعمودين
col1, col2 = st.columns(2)
inputs = {}

with col1:
    inputs['Time'] = st.number_input("Time (الوقت)", value=0.0)
    inputs['Amount'] = st.number_input("Amount (المبلغ $)", value=100.0, min_value=0.0)
    for i in range(1, 15):
        inputs[f'V{i}'] = st.number_input(f'V{i}', value=0.0, format="%.4f")

with col2:
    for i in range(15, 29):
        inputs[f'V{i}'] = st.number_input(f'V{i}', value=0.0, format="%.4f")
    st.info("💡 **نصيحة للعرض:** انسخ أي صف احتيال من ملف الإكسل والصق قيمه هنا لترى النموذج يكشفه!")

# --- 4. زر الفحص ---
st.markdown("---")
if st.button("🔍 فحص العملية الآن", use_container_width=True):
    # تجهيز البيانات بنفس ترتيب التدريب
    input_df = pd.DataFrame([inputs])[feature_names]
    input_scaled = scaler.transform(input_df)
    prediction = model.predict(input_scaled)[0]
    proba = model.predict_proba(input_scaled)[0]

    if prediction == 1:
        st.error(f"🚨 **تنبيه: عملية احتيال!**")
        st.error(f"نسبة الثقة بأنها احتيال: {proba[1]*100:.2f}%")
        st.progress(float(proba[1]))
    else:
        st.success(f"✅ **عملية سليمة**")
        st.success(f"نسبة الثقة بأنها سليمة: {proba[0]*100:.2f}%")
        st.progress(float(proba[0]))

    st.write("**تفاصيل الاحتمالات:**")
    st.write(f"- احتمال احتيال: {proba[1]:.4f}")
    st.write(f"- احتمال سليمة: {proba[0]:.4f}")

# --- 5. تذييل ---
st.markdown("---")
st.caption("مشروع تخرج | باستخدام SMOTE + Random Forest | Accuracy: 99.94% | F1-Score: 82.98%")