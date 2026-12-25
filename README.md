# app.py
import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(page_title="المخزن", layout="wide")
st.title("📦 إدارة المخزن")

conn = sqlite3.connect("store.db", check_same_thread=False)
conn.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, qty INTEGER, price REAL)")
conn.commit()

with st.form("add"):
    name = st.text_input("اسم المنتج")
    qty = st.number_input("الكمية", min_value=0, step=1)
    price = st.number_input("السعر", min_value=0.0, step=1.0)
    if st.form_submit_button("إضافة"):
        if name:
            conn.execute("INSERT INTO products (name, qty, price) VALUES (?, ?, ?)", (name, qty, price))
            conn.commit()
            st.success("تمت الإضافة")
            st.rerun()

df = pd.read_sql("SELECT id, name AS 'المنتج', qty AS 'الكمية', price AS 'السعر' FROM products", conn)
st.dataframe(df, use_container_width=True)

if not df.empty:
    del_id = st.number_input("رقم المنتج المراد حذفه", min_value=0, step=1)
    if st.button("حذف"):
        conn.execute("DELETE FROM products WHERE id=?", (del_id,))
        conn.commit()
        st.rerun()
