import csv
import io
import urllib.request
import streamlit as st

st.title("Fraud Detection Dashboard")
st.write("Credit Card Fraud Analysis")

URLS = [
    "https://raw.githubusercontent.com/dD2405/Credit-Card-Fraud-Detection/master/creditcard.csv",
    "https://raw.githubusercontent.com/nsuroghon/credit-card-fraud-detection/master/creditcard.csv",
    "https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv",
]

@st.cache_data
def load_rows():
    last_error = None
    for url in URLS:
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                text = resp.read().decode('utf-8')
            reader = csv.DictReader(io.StringIO(text))
            rows = list(reader)
            if rows and "Amount" in rows[0] and "Class" in rows[0]:
                return rows
        except Exception as e:
            last_error = e
            continue
    st.error(f"Could not load dataset from internet. Error: {last_error}")
    st.stop()

rows = load_rows()
total = len(rows)

def is_fraud(r):
    return str(r.get("Class","")).strip() in ("1", "1.0", "True")

fraud = sum(1 for r in rows if is_fraud(r))

st.write(f"Total Transactions: {total}")
st.write(f"Fraud Transactions: {fraud}")
st.write(f"Fraud Rate: {fraud/total*100:.2f}%")

st.subheader("Average Amount")
avg_fraud = sum(float(r["Amount"]) for r in rows if is_fraud(r)) / fraud
avg_normal = sum(float(r["Amount"]) for r in rows if not is_fraud(r)) / (total - fraud)
st.write(f"Avg Fraud Amount: {avg_fraud:.2f}")
st.write(f"Avg Normal Amount: {avg_normal:.2f}")

st.subheader("Fraud Losses")
total_fraud_money = sum(float(r["Amount"]) for r in rows if is_fraud(r))
max_fraud = max(float(r["Amount"]) for r in rows if is_fraud(r))
st.write(f"Total Lost to Fraud: {total_fraud_money:.2f}")
st.write(f"Biggest Fraud Transaction: {max_fraud:.2f}")

st.subheader("Filter by Amount")
min_amount = st.slider("Show transactions bigger than:", 0, 2000, 500)
big = [r for r in rows if float(r["Amount"]) > min_amount]
big_fraud = sum(1 for r in big if is_fraud(r))
st.write(f"Transactions over {min_amount}: {len(big)}")
st.write(f"Fraud among them: {big_fraud}")

st.subheader("Fraud vs Normal Chart")
st.markdown(f"""
<div style="background:#e0e0e0; padding:5px; border-radius:5px;">Normal: {total-fraud} <div style="background:green; width:100%; height:20px; border-radius:5px;"></div></div><br>
<div style="background:#e0e0e0; padding:5px; border-radius:5px;">Fraud: {fraud} <div style="background:red; width:{fraud/total*100*20:.1f}%; height:20px; border-radius:5px;"></div></div>
""", unsafe_allow_html=True)
st.subheader("Fraud Examples - Try These!")
fraud_indices = [i for i, r in enumerate(rows) if is_fraud(r)][:10]
st.write(f"Try these row numbers: {fraud_indices}")
st.subheader("Check One Transaction - Risk Score")
idx = st.number_input(f"Enter row number (0 to {total-1}):", 0, total-1, 0)
r = rows[idx]
amount = float(r['Amount'])
time_val = float(r['Time'])

score = 0
reasons = []

if amount > 1000:
    score += 1
    reasons.append("Amount > 1000 - Very high amount")
elif amount > 500:
    score += 1
    reasons.append("Amount > 500 - High amount")

if amount > 122:
    score += 1
    reasons.append("Amount higher than avg fraud amount")

hour = (time_val % 86400) / 3600
if hour < 6:
    score += 1
    reasons.append(f"Late night transaction - Hour: {hour:.1f}")

try:
    if float(r.get('V14', 0)) < -2:
        score += 1
        reasons.append("V14 < -2 - Suspicious pattern")
except:
    pass

try:
    if float(r.get('V12', 0)) < -2:
        score += 1
        reasons.append("V12 < -2 - Suspicious pattern")
except:
    pass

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

if is_fraud(r):
    st.write("Actual Label: FRAUD")
else:
    st.write("Actual Label: Normal")
