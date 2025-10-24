import streamlit as st
import sqlite3
import pandas as pd
from io import BytesIO

# === Khởi tạo database ===
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            visi_coin INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    return conn

conn = init_db()

# === Giao diện chính ===
st.title("🏦 VISI Bank - Quản lý điểm & VISICoin")

menu = st.sidebar.selectbox("Chọn chức năng", ["Xem danh sách", "Thêm học sinh", "Cập nhật VISICoin", "Tải database"])

# === Xem danh sách học sinh ===
if menu == "Xem danh sách":
    df = pd.read_sql_query("SELECT * FROM students", conn)
    st.dataframe(df)

# === Thêm học sinh mới ===
elif menu == "Thêm học sinh":
    name = st.text_input("Tên học sinh:")
    if st.button("Thêm"):
        if name.strip() == "":
            st.warning("Vui lòng nhập tên học sinh.")
        else:
            conn.execute("INSERT INTO students (name) VALUES (?)", (name,))
            conn.commit()
            st.success(f"✅ Đã thêm học sinh {name}")

# === Cập nhật VISICoin ===
elif menu == "Cập nhật VISICoin":
    df = pd.read_sql_query("SELECT * FROM students", conn)
    if len(df) == 0:
        st.info("Chưa có học sinh nào.")
    else:
        student = st.selectbox("Chọn học sinh:", df["name"])
        coin = st.number_input("Số VISICoin thay đổi (+ hoặc -):", step=1)
        if st.button("Cập nhật"):
            conn.execute("UPDATE students SET visi_coin = visi_coin + ? WHERE name = ?", (coin, student))
            conn.commit()
            st.success(f"Đã cập nhật {coin:+} VISICoin cho {student}")

# === Tải database về máy ===
elif menu == "Tải database":
    with open("database.db", "rb") as f:
        st.download_button(
            label="📥 Tải database.db",
            data=f,
            file_name="database.db",
            mime="application/octet-stream"
        )
    st.info("Bạn có thể tải file .db này về để lưu trữ hoặc dùng cho bản backup.")

