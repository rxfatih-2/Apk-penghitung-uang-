import os
import streamlit as st
import pandas as pd
from datetime import date

FILE_DATA = "data_transaksi.csv"
KOLOM = ["Tanggal", "Jenis", "Kategori", "Nominal"]

st.set_page_config(page_title="Penghitung Penghasilan", page_icon="💰", layout="centered")

st.title("💰 Aplikasi Penghitung Penghasilan")
st.write("Data tersimpan otomatis ke file CSV dan grafik terupdate langsung.")


def muat_data() -> pd.DataFrame:
    if os.path.exists(FILE_DATA):
        df = pd.read_csv(FILE_DATA)
        if list(df.columns) == KOLOM:
            df["Nominal"] = pd.to_numeric(df["Nominal"], errors="coerce").fillna(0)
            return df
    return pd.DataFrame(columns=KOLOM)


def simpan_data(df: pd.DataFrame) -> None:
    df.to_csv(FILE_DATA, index=False)


if "df_transaksi" not in st.session_state:
    st.session_state.df_transaksi = muat_data()

with st.form("form_transaksi", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        tanggal = st.date_input("Tanggal", value=date.today())
        jenis = st.selectbox("Jenis", ["Pemasukan", "Pengeluaran"])
    with col2:
        kategori = st.text_input("Kategori / Sumber", placeholder="Contoh: Gaji, Freelance, Makan")
        nominal = st.number_input("Nominal (Rp)", min_value=0, step=1000)

    simpan = st.form_submit_button("Tambah & Simpan")

    if simpan:
        if kategori.strip() == "" or nominal <= 0:
            st.warning("Isi kategori dan nominal lebih dari 0 ya.")
        else:
            baris_baru = pd.DataFrame([{
                "Tanggal": str(tanggal),
                "Jenis": jenis,
                "Kategori": kategori.strip(),
                "Nominal": float(nominal)
            }])
            st.session_state.df_transaksi = pd.concat(
                [st.session_state.df_transaksi, baris_baru],
                ignore_index=True
            )
            simpan_data(st.session_state.df_transaksi)
            st.success("Transaksi disimpan ke data_transaksi.csv!")

st.divider()

df = st.session_state.df_transaksi

if not df.empty:
    total_masuk = df[df["Jenis"] == "Pemasukan"]["Nominal"].sum()
    total_keluar = df[df["Jenis"] == "Pengeluaran"]["Nominal"].sum()
    saldo_bersih = total_masuk - total_keluar

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Pemasukan", f"Rp {total_masuk:,.0f}")
    m2.metric("Total Pengeluaran", f"Rp {total_keluar:,.0f}")
    m3.metric("Saldo Bersih", f"Rp {saldo_bersih:,.0f}")

    st.subheader("📊 Perbandingan Pemasukan vs Pengeluaran")
    perbandingan = pd.DataFrame({
        "Nominal (Rp)": [total_masuk, total_keluar]
    }, index=["Pemasukan", "Pengeluaran"])
    st.bar_chart(perbandingan)

    st.subheader("Riwayat Transaksi")
    st.dataframe(df, use_container_width=True)

    col_dl, col_del = st.columns(2)
    with col_dl:
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Laporan (CSV)",
            data=csv,
            file_name="laporan_penghasilan.csv",
            mime="text/csv",
            use_container_width=True
        )
    with col_del:
        if st.button("🗑️ Hapus Semua Data", use_container_width=True):
            st.session_state.df_transaksi = pd.DataFrame(columns=KOLOM)
            simpan_data(st.session_state.df_transaksi)
            st.rerun()
else:
    st.info("Belum ada transaksi. Masukkan data pertamamu di form atas.")
