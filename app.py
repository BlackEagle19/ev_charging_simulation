# app.py
# Streamlit Dashboard: Kullanıcı parametreleri ayarlar ve simülasyonu çalıştırır.
# Çalıştırmak için:  streamlit run app.py

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

from simulation import simulasyonu_calistir, VARSAYILAN_PARAMETRELER
from utils import (
    metrikleri_hesapla,
    grafik_kuyruk_uzunlugu,
    grafik_doluluk_orani,
    grafik_sarj_tipi_kullanim,
    grafik_durum_dagılimi,
)

# ─────────────────────────────────────────────
# SAYFA YAPISI
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="EV Sarj Simulasyonu",
    layout="wide"
)

st.title("Elektrikli Arac Sarj Istasyonu Simulasyonu")
st.markdown("**Benzetim Programlari Dersi - Vize Projesi**")
st.markdown("---")

# ─────────────────────────────────────────────
# SOL PANEL: PARAMETRELER
# ─────────────────────────────────────────────

st.sidebar.header("Simulasyon Parametreleri")

hizli_sarj_sayisi = st.sidebar.slider(
    "Hızlı Şarj Ünitesi Sayısı", 1, 6,
    VARSAYILAN_PARAMETRELER["hizli_sarj_sayisi"]
)
yavas_sarj_sayisi = st.sidebar.slider(
    "Yavaş Şarj Ünitesi Sayısı", 1, 8,
    VARSAYILAN_PARAMETRELER["yavas_sarj_sayisi"]
)
sim_suresi = st.sidebar.slider(
    "Simülasyon Süresi (dakika)", 60, 1440,
    VARSAYILAN_PARAMETRELER["sim_suresi"], step=60
)
ort_gelis_araligi = st.sidebar.slider(
    "Ort. Araç Geliş Aralığı (dakika)", 2, 20,
    VARSAYILAN_PARAMETRELER["ort_gelis_araligi"]
)
maks_bekleme = st.sidebar.slider(
    "Maks. Bekleme Süresi (dakika)", 5, 60,
    VARSAYILAN_PARAMETRELER["maks_bekleme"]
)
hizli_sarj_gucu = st.sidebar.number_input(
    "Hızlı Şarj Gücü (kW)", 20, 150,
    VARSAYILAN_PARAMETRELER["hizli_sarj_gucu"]
)
yavas_sarj_gucu = st.sidebar.number_input(
    "Yavaş Şarj Gücü (kW)", 3, 50,
    VARSAYILAN_PARAMETRELER["yavas_sarj_gucu"]
)
hizli_sarj_esigi = st.sidebar.slider(
    "Hızlı Şarj Eşiği – Batarya (%)", 10, 60,
    VARSAYILAN_PARAMETRELER["hizli_sarj_esigi"]
)
hedef_batarya = st.sidebar.slider(
    "Hedef Batarya Seviyesi (%)", 50, 100,
    VARSAYILAN_PARAMETRELER["hedef_batarya"]
)
seed = st.sidebar.number_input(
    "Rastgelelik Seed Değeri", 0, 9999,
    VARSAYILAN_PARAMETRELER["seed"]
)

# ─────────────────────────────────────────────
# SİMÜLASYON ÇALIŞTIRMA
# ─────────────────────────────────────────────

calistir = st.sidebar.button("Simulasyonu Calistir", use_container_width=True)

if calistir:
    parametreler = {
        "hizli_sarj_sayisi": hizli_sarj_sayisi,
        "yavas_sarj_sayisi": yavas_sarj_sayisi,
        "sim_suresi": sim_suresi,
        "ort_gelis_araligi": ort_gelis_araligi,
        "maks_bekleme": maks_bekleme,
        "hizli_sarj_gucu": hizli_sarj_gucu,
        "yavas_sarj_gucu": yavas_sarj_gucu,
        "batarya_min": VARSAYILAN_PARAMETRELER["batarya_min"],
        "batarya_maks": VARSAYILAN_PARAMETRELER["batarya_maks"],
        "hizli_sarj_esigi": hizli_sarj_esigi,
        "hedef_batarya": hedef_batarya,
        "seed": seed
    }

    with st.spinner("Simülasyon çalışıyor..."):
        df_araclar, df_kuyruk = simulasyonu_calistir(parametreler)
        metrikler = metrikleri_hesapla(df_araclar, df_kuyruk, parametreler)

    # ── ÖZEt METRİKLER ──
    st.subheader("Ozet Metrikler")
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Toplam Araç", metrikler.get("Toplam Araç", 0))
    col2.metric("Şarj Edilen", metrikler.get("Şarj Edilen", 0))
    col3.metric("İstasyonu Terk Eden", metrikler.get("Ayrılan (Bekleme Sınırı)", 0))
    col4.metric("Ort. Bekleme (dk)", metrikler.get("Ort. Bekleme Süresi (dk)", 0))

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Hizli Sarj Kullanan", metrikler.get("Hızlı Şarj Kullanan", 0))
    col6.metric("Yavas Sarj Kullanan", metrikler.get("Yavaş Şarj Kullanan", 0))
    col7.metric("Hizli Unite Doluluk (%)", metrikler.get("Hızlı Şarj Kullanım Oranı (%)", 0))
    col8.metric("Yavas Unite Doluluk (%)", metrikler.get("Yavaş Şarj Kullanım Oranı (%)", 0))

    st.markdown("---")

    # ── GRAFİKLER ──
    st.subheader("Grafikler")

    # 2 sütunlu düzen
    grc1, grc2 = st.columns(2)

    # Grafik 1 – Kuyruk uzunluğu
    with grc1:
        st.markdown("**Zaman İçinde Kuyruk Uzunluğu**")
        fig1, ax1 = plt.subplots(figsize=(6, 3))
        ax1.plot(df_kuyruk["zaman"], df_kuyruk["toplam_kuyruk"],
                 color="#E74C3C", linewidth=1.5)
        ax1.fill_between(df_kuyruk["zaman"], df_kuyruk["toplam_kuyruk"],
                         alpha=0.2, color="#E74C3C")
        ax1.set_xlabel("Zaman (dakika)")
        ax1.set_ylabel("Kuyruk Uzunluğu")
        ax1.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig1)
        plt.close()

    # Grafik 2 – Doluluk oranı
    with grc2:
        st.markdown("**İstasyon Doluluk Oranı**")
        hizli_oran = df_kuyruk["hizli_dolu"] / hizli_sarj_sayisi * 100
        yavas_oran = df_kuyruk["yavas_dolu"] / yavas_sarj_sayisi * 100
        fig2, ax2 = plt.subplots(figsize=(6, 3))
        ax2.plot(df_kuyruk["zaman"], hizli_oran, color="#3498DB",
                 linewidth=1.5, label="Hızlı (%)")
        ax2.plot(df_kuyruk["zaman"], yavas_oran, color="#2ECC71",
                 linewidth=1.5, label="Yavaş (%)", linestyle="--")
        ax2.set_xlabel("Zaman (dakika)")
        ax2.set_ylabel("Doluluk (%)")
        ax2.set_ylim(0, 110)
        ax2.legend()
        ax2.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

    grc3, grc4 = st.columns(2)

    # Grafik 3 – Şarj tipi kullanım
    with grc3:
        st.markdown("**Şarj Tipi Kullanım Sayısı**")
        sarj_edilenler = df_araclar[df_araclar["durum"] == "sarj_edildi"]
        tip_sayisi = sarj_edilenler["sarj_tipi"].value_counts()
        fig3, ax3 = plt.subplots(figsize=(5, 3))
        renkler = ["#3498DB", "#2ECC71"]
        etiketler = [("Hızlı" if t == "hizli" else "Yavaş") for t in tip_sayisi.index]
        ax3.bar(etiketler, tip_sayisi.values, color=renkler[:len(tip_sayisi)], width=0.5)
        for i, v in enumerate(tip_sayisi.values):
            ax3.text(i, v + 0.3, str(v), ha="center", fontweight="bold")
        ax3.set_ylabel("Araç Sayısı")
        ax3.grid(True, axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close()

    # Grafik 4 – Durum dağılımı (pasta)
    with grc4:
        st.markdown("**Araç Durum Dağılımı**")
        durum = df_araclar["durum"].value_counts()
        etiket = [("Şarj Edildi" if d == "sarj_edildi" else "Terk Etti") for d in durum.index]
        fig4, ax4 = plt.subplots(figsize=(5, 3))
        ax4.pie(durum.values, labels=etiket, autopct="%1.1f%%",
                colors=["#27AE60", "#E74C3C"][:len(durum)],
                startangle=90,
                wedgeprops=dict(edgecolor="white", linewidth=1.5))
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close()

    st.markdown("---")

    # ── ARAÇ KAYIT TABLOSU ──
    st.subheader("Arac Kayit Tablosu")
    st.dataframe(df_araclar.rename(columns={
        "arac_id": "Araç ID",
        "gelis_zamani": "Geliş (dk)",
        "batarya_seviyesi": "Batarya (%)",
        "sarj_tipi": "Şarj Tipi",
        "bekleme_suresi": "Bekleme (dk)",
        "sarj_suresi": "Şarj Süresi (dk)",
        "sistemde_kalma": "Toplam Süre (dk)",
        "durum": "Durum"
    }), use_container_width=True, height=300)

else:
    # Henüz simülasyon çalıştırılmadıysa bilgi mesajı
    st.info("Sol panelden parametreleri ayarlayin ve 'Simulasyonu Calistir' butonuna tiklayin.")

    st.markdown("""
    ### Proje Hakkinda
    Bu simulasyon, bir elektrikli arac sarj istasyonunu modellemektedir.
    
    **Temel Özellikler:**
    - Batarya seviyesine gore otomatik sarj tipi secimi
    - Kuyruk yonetimi ve maksimum bekleme suresi
    - Gercek zamanli metrik hesaplama
    - Gorsel grafikler ve analiz
    
    **Kullanılan Kütüphaneler:**
    - `SimPy` - Olay tabanli simulasyon
    - `pandas` - Veri analizi
    - `matplotlib` - Grafik uretimi
    - `Streamlit` - Dashboard arayuzu
    """)
