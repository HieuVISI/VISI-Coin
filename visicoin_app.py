import streamlit as st
import sqlite3
import pandas as pd
import io

DB_FILE = "visicoin.db"

# -----------------------
# 1. Khởi tạo database
# -----------------------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            class TEXT NOT NULL,
            coin INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def get_conn():
    return sqlite3.connect(DB_FILE)

# -----------------------
# 2. Các thao tác dữ liệu
# -----------------------
def add_student(name, class_name):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO students (name, class, coin) VALUES (?, ?, 0)", (name, class_name))
    conn.commit()
    conn.close()

def update_coin(student_id, delta):
    conn = get_conn()
    c = conn.cursor()
    c.execute("UPDATE students SET coin = MAX(0, coin + ?) WHERE id = ?", (delta, student_id))
    conn.commit()
    conn.close()

def delete_student(student_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()

def get_all_students():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM students", conn)
    conn.close()
    return df

# -----------------------
# 3. Giao diện Streamlit
# -----------------------
st.set_page_config(page_title="Ngân hàng điểm - VISICoin", page_icon="🏦", layout="centered")

st.title("🏦 Ngân hàng điểm - VISICoin (Admin)")

init_db()

# Hiển thị danh sách học sinh
st.subheader("📋 Danh sách học sinh")
df = get_all_students()
st.dataframe(df, use_container_width=True)

# -----------------------
# 4. Thêm học sinh
# -----------------------
st.subheader("➕ Thêm học sinh mới")
with st.form("add_form"):
    col1, col2 = st.columns(2)
    name = col1.text_input("Họ tên")
    class_name = col2.text_input("Lớp")
    submitted = st.form_submit_button("Thêm học sinh")
    if submitted:
        if name and class_name:
            add_student(name, class_name)
            st.success(f"✅ Đã thêm học sinh: {name} ({class_name})")
            st.rerun()
        else:
            st.warning("Vui lòng nhập đủ họ tên và lớp.")

# -----------------------
# 5. Cập nhật VISICoin
# -----------------------
st.subheader("⚙️ Cập nhật VISICoin")
if len(df) > 0:
    selected_name = st.selectbox("Chọn học sinh", df["name"])
    delta = st.number_input("Thay đổi VISICoin (+/-)", step=1, value=1)
    col_up1, col_up2 = st.columns(2)
    if col_up1.button("Cộng điểm"):
        sid = df[df["name"] == selected_name]["id"].values[0]
        update_coin(sid, delta)
        st.success(f"Đã cộng {delta} VISICoin cho {selected_name}")
        st.rerun()
    if col_up2.button("Trừ điểm"):
        sid = df[df["name"] == selected_name]["id"].values[0]
        update_coin(sid, -delta)
        st.warning(f"Đã trừ {delta} VISICoin của {selected_name}")
        st.rerun()
else:
    st.info("Chưa có học sinh nào. Thêm mới ở phần trên nhé.")

# -----------------------
# 6. Xóa học sinh
# -----------------------
st.subheader("🗑️ Xóa học sinh")
if len(df) > 0:
    selected_del = st.selectbox("Chọn học sinh để xóa", df["name"], key="del")
    if st.button("Xóa học sinh"):
        sid = df[df["name"] == selected_del]["id"].values[0]
        delete_student(sid)
        st.error(f"Đã xóa học sinh {selected_del}")
        st.rerun()

# -----------------------
# 7. Nút tải database
# -----------------------
st.subheader("💾 Tải database hiện tại")
with open(DB_FILE, "rb") as f:
    st.download_button(
        label="⬇️ Tải file SQLite (.db)",
        data=f,
        file_name=DB_FILE,
        mime="application/octet-stream"
    )

st.caption("Lưu ý: database này chỉ tồn tại tạm thời trong container Streamlit. Sau khi app khởi động lại, dữ liệu sẽ bị reset.")
