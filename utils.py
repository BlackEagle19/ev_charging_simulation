# utils.py
# Yardımcı fonksiyonlar: metrik hesaplama ve grafik üretimi

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os


# ─────────────────────────────────────────────
# METRİK HESAPLAMA
# ─────────────────────────────────────────────

def metrikleri_hesapla(df_araclar, df_kuyruk, parametreler):
    """
    Simülasyon sonuçlarından özet metrikleri hesaplar ve sözlük olarak döndürür.
    """
    if df_araclar.empty:
        return {}

    sarj_edilenler = df_araclar[df_araclar["durum"] == "sarj_edildi"]
    ayrilanlar = df_araclar[df_araclar["durum"] == "ayrildi"]
    hizli_kullananlar = sarj_edilenler[sarj_edilenler["sarj_tipi"] == "hizli"]
    yavas_kullananlar = sarj_edilenler[sarj_edilenler["sarj_tipi"] == "yavas"]

    toplam_arac = len(df_araclar)
    sarj_edilen_sayi = len(sarj_edilenler)
    ayrilan_sayi = len(ayrilanlar)

    # Bekleme süresi istatistikleri
    ort_bekleme = df_araclar["bekleme_suresi"].mean()
    maks_bekleme = df_araclar["bekleme_suresi"].max()

    # Ünite kullanım oranı
    sim_suresi = parametreler["sim_suresi"]
    hizli_kullanilebilir_sure = parametreler["hizli_sarj_sayisi"] * sim_suresi
    yavas_kullanilebilir_sure = parametreler["yavas_sarj_sayisi"] * sim_suresi

    hizli_kullanim_orani = (
        hizli_kullananlar["sarj_suresi"].sum() / hizli_kullanilebilir_sure * 100
        if hizli_kullanilebilir_sure > 0 else 0
    )
    yavas_kullanim_orani = (
        yavas_kullananlar["sarj_suresi"].sum() / yavas_kullanilebilir_sure * 100
        if yavas_kullanilebilir_sure > 0 else 0
    )

    # Ortalama kuyruk uzunluğu
    ort_kuyruk = df_kuyruk["toplam_kuyruk"].mean() if not df_kuyruk.empty else 0

    return {
        "Toplam Araç": toplam_arac,
        "Şarj Edilen": sarj_edilen_sayi,
        "Ayrılan (Bekleme Sınırı)": ayrilan_sayi,
        "Hızlı Şarj Kullanan": len(hizli_kullananlar),
        "Yavaş Şarj Kullanan": len(yavas_kullananlar),
        "Ort. Bekleme Süresi (dk)": round(ort_bekleme, 2),
        "Maks. Bekleme Süresi (dk)": round(maks_bekleme, 2),
        "Hızlı Şarj Kullanım Oranı (%)": round(hizli_kullanim_orani, 1),
        "Yavaş Şarj Kullanım Oranı (%)": round(yavas_kullanim_orani, 1),
        "Ort. Kuyruk Uzunluğu": round(ort_kuyruk, 2)
    }


def metrikleri_yazdir(metrikler, senaryo_adi=""):
    """
    Hesaplanan metrikleri konsola düzenli şekilde yazdırır.
    """
    baslik = f"📊 {senaryo_adi} SONUÇLARI" if senaryo_adi else "📊 SİMÜLASYON SONUÇLARI"
    print("\n" + "=" * 50)
    print(baslik)
    print("=" * 50)
    for k, v in metrikler.items():
        print(f"  {k:<35}: {v}")
    print("=" * 50)


# ─────────────────────────────────────────────
# GRAFİKLER
# ─────────────────────────────────────────────

def grafik_kuyruk_uzunlugu(df_kuyruk, kayit_klasoru="grafik_ciktilari"):
    """
    Zaman içinde toplam kuyruk uzunluğunu çizer.
    Grafik 1: Kuyruk Uzunluğu vs Zaman
    """
    os.makedirs(kayit_klasoru, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df_kuyruk["zaman"], df_kuyruk["toplam_kuyruk"],
            color="#E74C3C", linewidth=1.5, label="Toplam Kuyruk")
    ax.fill_between(df_kuyruk["zaman"], df_kuyruk["toplam_kuyruk"],
                    alpha=0.2, color="#E74C3C")
    ax.set_title("Zaman İçinde Kuyruk Uzunluğu", fontsize=14, fontweight="bold")
    ax.set_xlabel("Zaman (dakika)")
    ax.set_ylabel("Kuyrukta Bekleyen Araç Sayısı")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    dosya = os.path.join(kayit_klasoru, "1_kuyruk_uzunlugu.png")
    plt.savefig(dosya, dpi=120)
    plt.close()
    print(f"  ✅ Grafik kaydedildi: {dosya}")


def grafik_doluluk_orani(df_kuyruk, parametreler, kayit_klasoru="grafik_ciktilari"):
    """
    Zaman içinde hızlı ve yavaş şarj ünitelerinin doluluk oranını çizer.
    Grafik 2: İstasyon Doluluk Oranı vs Zaman
    """
    os.makedirs(kayit_klasoru, exist_ok=True)

    hizli_oran = df_kuyruk["hizli_dolu"] / parametreler["hizli_sarj_sayisi"] * 100
    yavas_oran = df_kuyruk["yavas_dolu"] / parametreler["yavas_sarj_sayisi"] * 100

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df_kuyruk["zaman"], hizli_oran, color="#3498DB",
            linewidth=1.5, label="Hızlı Şarj Doluluk (%)")
    ax.plot(df_kuyruk["zaman"], yavas_oran, color="#2ECC71",
            linewidth=1.5, label="Yavaş Şarj Doluluk (%)", linestyle="--")
    ax.set_title("Zaman İçinde İstasyon Doluluk Oranı", fontsize=14, fontweight="bold")
    ax.set_xlabel("Zaman (dakika)")
    ax.set_ylabel("Doluluk Oranı (%)")
    ax.set_ylim(0, 110)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    dosya = os.path.join(kayit_klasoru, "2_doluluk_orani.png")
    plt.savefig(dosya, dpi=120)
    plt.close()
    print(f"  ✅ Grafik kaydedildi: {dosya}")


def grafik_sarj_tipi_kullanim(df_araclar, kayit_klasoru="grafik_ciktilari"):
    """
    Hızlı ve yavaş şarj kullanan araç sayılarını çubuk grafik ile gösterir.
    Grafik 3: Şarj Tipi Kullanım Sayısı
    """
    os.makedirs(kayit_klasoru, exist_ok=True)
    sarj_edilenler = df_araclar[df_araclar["durum"] == "sarj_edildi"]
    sayilar = sarj_edilenler["sarj_tipi"].value_counts()

    fig, ax = plt.subplots(figsize=(6, 5))
    renkler = ["#3498DB", "#2ECC71"]
    etiketler = [("Hızlı Şarj" if t == "hizli" else "Yavaş Şarj") for t in sayilar.index]
    ax.bar(etiketler, sayilar.values, color=renkler[:len(sayilar)], width=0.5, edgecolor="white")
    for i, v in enumerate(sayilar.values):
        ax.text(i, v + 0.5, str(v), ha="center", fontweight="bold")
    ax.set_title("Hızlı ve Yavaş Şarj Kullanım Sayısı", fontsize=14, fontweight="bold")
    ax.set_ylabel("Araç Sayısı")
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    dosya = os.path.join(kayit_klasoru, "3_sarj_tipi_kullanim.png")
    plt.savefig(dosya, dpi=120)
    plt.close()
    print(f"  ✅ Grafik kaydedildi: {dosya}")


def grafik_durum_dagılimi(df_araclar, kayit_klasoru="grafik_ciktilari"):
    """
    Şarj edilen ve ayrılan (bekleme sınırını aşan) araç sayılarını gösterir.
    Grafik 4: Bekleyen ve Ayrılan Araç Sayısı
    """
    os.makedirs(kayit_klasoru, exist_ok=True)
    durum_sayilari = df_araclar["durum"].value_counts()
    etiketler = [("Şarj Edildi" if d == "sarj_edildi" else "İstasyonu Terk Etti")
                 for d in durum_sayilari.index]
    renkler = ["#27AE60", "#E74C3C"]

    fig, ax = plt.subplots(figsize=(6, 5))
    wedges, texts, autotexts = ax.pie(
        durum_sayilari.values,
        labels=etiketler,
        autopct="%1.1f%%",
        colors=renkler[:len(durum_sayilari)],
        startangle=90,
        wedgeprops=dict(edgecolor="white", linewidth=2)
    )
    ax.set_title("Şarj Edilen ve İstasyonu Terk Eden Araç Oranı",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    dosya = os.path.join(kayit_klasoru, "4_durum_dagilimi.png")
    plt.savefig(dosya, dpi=120)
    plt.close()
    print(f"  ✅ Grafik kaydedildi: {dosya}")


def grafik_senaryo_karsilastirma_bekleme(senaryo_sonuclari, kayit_klasoru="grafik_ciktilari"):
    """
    Farklı senaryo konfigürasyonları için ortalama bekleme sürelerini karşılaştırır.
    Grafik 5: Senaryo Karşılaştırması - Ortalama Bekleme Süresi
    """
    os.makedirs(kayit_klasoru, exist_ok=True)
    senaryolar = [s["ad"] for s in senaryo_sonuclari]
    beklemeler = [s["metrikler"].get("Ort. Bekleme Süresi (dk)", 0) for s in senaryo_sonuclari]

    fig, ax = plt.subplots(figsize=(8, 5))
    renkler = ["#E74C3C", "#3498DB", "#2ECC71", "#F39C12"]
    bars = ax.bar(senaryolar, beklemeler, color=renkler[:len(senaryolar)],
                  width=0.5, edgecolor="white")
    for bar, val in zip(bars, beklemeler):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                f"{val:.2f} dk", ha="center", fontweight="bold")
    ax.set_title("Senaryolara Göre Ortalama Bekleme Süresi", fontsize=14, fontweight="bold")
    ax.set_ylabel("Ortalama Bekleme (dakika)")
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    dosya = os.path.join(kayit_klasoru, "5_senaryo_bekleme.png")
    plt.savefig(dosya, dpi=120)
    plt.close()
    print(f"  ✅ Grafik kaydedildi: {dosya}")


def grafik_senaryo_karsilastirma_kayip(senaryo_sonuclari, kayit_klasoru="grafik_ciktilari"):
    """
    Farklı senaryolarda istasyonu terk eden (kayıp) araç sayısını karşılaştırır.
    Grafik 6: Senaryo Karşılaştırması - Araç Kaybı
    """
    os.makedirs(kayit_klasoru, exist_ok=True)
    senaryolar = [s["ad"] for s in senaryo_sonuclari]
    kayiplar = [s["metrikler"].get("Ayrılan (Bekleme Sınırı)", 0) for s in senaryo_sonuclari]

    fig, ax = plt.subplots(figsize=(8, 5))
    renkler = ["#E74C3C", "#3498DB", "#2ECC71", "#F39C12"]
    bars = ax.bar(senaryolar, kayiplar, color=renkler[:len(senaryolar)],
                  width=0.5, edgecolor="white")
    for bar, val in zip(bars, kayiplar):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                str(val), ha="center", fontweight="bold")
    ax.set_title("Senaryolara Göre İstasyonu Terk Eden Araç Sayısı",
                 fontsize=14, fontweight="bold")
    ax.set_ylabel("Araç Sayısı")
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    dosya = os.path.join(kayit_klasoru, "6_senaryo_arac_kaybi.png")
    plt.savefig(dosya, dpi=120)
    plt.close()
    print(f"  ✅ Grafik kaydedildi: {dosya}")


def tum_grafikleri_olustur(df_araclar, df_kuyruk, parametreler,
                           senaryo_sonuclari=None, kayit_klasoru="grafik_ciktilari"):
    """
    Tüm grafikleri tek seferde üretir.
    """
    print("\n📈 Grafikler oluşturuluyor...")
    grafik_kuyruk_uzunlugu(df_kuyruk, kayit_klasoru)
    grafik_doluluk_orani(df_kuyruk, parametreler, kayit_klasoru)
    grafik_sarj_tipi_kullanim(df_araclar, kayit_klasoru)
    grafik_durum_dagılimi(df_araclar, kayit_klasoru)

    if senaryo_sonuclari:
        grafik_senaryo_karsilastirma_bekleme(senaryo_sonuclari, kayit_klasoru)
        grafik_senaryo_karsilastirma_kayip(senaryo_sonuclari, kayit_klasoru)

    print(f"\n  Tüm grafikler '{kayit_klasoru}/' klasörüne kaydedildi.")


# ─────────────────────────────────────────────
# SENARYO TABLOLARI
# ─────────────────────────────────────────────

def senaryo_tablosu_yazdir(senaryo_sonuclari):
    """
    Farklı senaryoların sonuçlarını karşılaştırmalı tablo olarak yazdırır.
    """
    print("\n" + "=" * 70)
    print("📋 SENARYO KARŞILAŞTIRMA TABLOSU")
    print("=" * 70)

    # Başlıklar
    basliklar = ["Senaryo", "Toplam", "Şarj", "Ayrılan",
                 "Ort.Bekleme", "Hızlı%", "Yavaş%"]
    print(f"{'Senaryo':<20} {'Toplam':>7} {'Şarj':>7} {'Ayrılan':>8} "
          f"{'Ort.Bekleme':>12} {'Hızlı%':>7} {'Yavaş%':>7}")
    print("-" * 70)

    for s in senaryo_sonuclari:
        m = s["metrikler"]
        print(
            f"{s['ad']:<20} "
            f"{m.get('Toplam Araç', 0):>7} "
            f"{m.get('Şarj Edilen', 0):>7} "
            f"{m.get('Ayrılan (Bekleme Sınırı)', 0):>8} "
            f"{m.get('Ort. Bekleme Süresi (dk)', 0):>12.2f} "
            f"{m.get('Hızlı Şarj Kullanım Oranı (%)', 0):>7.1f} "
            f"{m.get('Yavaş Şarj Kullanım Oranı (%)', 0):>7.1f}"
        )

    print("=" * 70)


def senaryo_df_olustur(senaryo_sonuclari):
    """
    Senaryo sonuçlarını pandas DataFrame'e çevirir (rapor için kullanılabilir).
    """
    satirlar = []
    for s in senaryo_sonuclari:
        satir = {"Senaryo": s["ad"]}
        satir.update(s["metrikler"])
        satirlar.append(satir)
    return pd.DataFrame(satirlar)
