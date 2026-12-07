st.subheader("Check One Transaction - Risk Score")

idx = st.number_input(f"Enter row number (0 to {total-1}):", 0, total-1, 0)
r = rows[idx]

amount = float(r['Amount'])
time_val = float(r['Time'])

# حساب Risk Score من 6
score = 0
reasons = []

# 1 - مبلغ كبير جدا
if amount > 1000:
    score += 1
    reasons.append("Amount > 1000 - Very high amount")
elif amount > 500:
    score += 1
    reasons.append("Amount > 500 - High amount")

# 2 - مبلغ أكبر من متوسط الاحتيال (122)
if amount > 122:
    score += 1
    reasons.append("Amount higher than avg fraud amount")

# 3 - وقت متأخر بالليل (0 - 6 صباحا)
hour = (time_val % 86400) / 3600
if hour < 6:
    score += 1
    reasons.append(f"Late night transaction - Hour: {hour:.1f}")

# 4 - V14 منخفض جدا (علامة احتيال قوية)
try:
    if float(r.get('V14', 0)) < -2:
        score += 1
        reasons.append("V14 < -2 - Suspicious pattern")
except:
    pass

# 5 - V12 منخفض جدا
try:
    if float(r.get('V12', 0)) < -2:
        score += 1
        reasons.append("V12 < -2 - Suspicious pattern")
except:
    pass

# 6 - V10 منخفض جدا
try:
    if float(r.get('V10', 0)) < -2:
        score += 1
        reasons.append("V10 < -2 - Suspicious pattern")
except:
    pass

st.write(f"Amount: {amount}")
st.write(f"Time: {time_val}")
st.write(f"Hour of day: {hour:.1f}")
st.write(f"Risk Score: {score}/6")
st.progress(score / 6)

if reasons:
    st.write("Reasons:")
    for reason in reasons:
        st.write(f"- {reason}")

if score >= 3:
    st.error(f"🚨 FRAUD - Risk Score: {score}/6")
elif score >= 1:
    st.warning(f"⚠️ SUSPICIOUS - Risk Score: {score}/6")
else:
    st.success(f"✅ SAFE - Risk Score: {score}/6")

# للتأكيد مع البيانات الحقيقية
if is_fraud(r):
    st.write("Actual Label: FRAUD")
else:
    st.write("Actual Label: Normal")
