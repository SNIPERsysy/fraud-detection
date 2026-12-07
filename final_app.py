import csv
import streamlit as st

st.title("Fraud Detection Dashboard")
st.write("Credit Card Fraud Analysis")

with open("creditcard.csv", newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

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

st.subheader("Check One Transaction")
idx = st.number_input("Enter row number (0 to 284806):", 0, 284806, 0)
r = rows[idx]
st.write(f"Amount: {r['Amount']}")
st.write(f"Time: {r['Time']}")
if is_fraud(r):
    st.error("⚠️ FRAUD!")
else:
    st.success("✅ Normal")