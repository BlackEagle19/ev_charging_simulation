# main.py
# Giriş Noktası: Simülasyonu çalıştırır, metrikleri hesaplar, grafikleri üretir.
# Terminalde doğrudan "python main.py" komutuyla çalıştırılır.

import os
import pandas as pd
from simulation import simulasyonu_calistir, VARSAYILAN_PARAMETRELER
from utils import (
    metrikleri_hesapla,
    metrikleri_yazdir,
    tum_grafikleri_olustur,
    senaryo_tablosu_yazdir,
    senaryo_df_olustur
)

# ─────────────────────────────────────────────
# SENARYO TANIMLAMALARI
# ─────────────────────────────────────────────

SENARYOLAR = [
    {
        "ad": "Senaryo 1\n(1H+2Y)",   # 1 hızlı, 2 yavaş ünite
        "parametreler": {
            **VARSAYILAN_PARAMETRELER,
            "hizli_sarj_sayisi": 1,
            "yavas_sarj_sayisi": 2,
        }
    },
    {
        "ad": "Senaryo 2\n(2H+3Y)",   # 2 hızlı, 3 yavaş ünite (varsayılan)
        "parametreler": {
            **VARSAYILAN_PARAMETRELER,
            "hizli_sarj_sayisi": 2,
            "yavas_sarj_sayisi": 3,
        }
    },
    {
        "ad": "Senaryo 3\n(3H+4Y)",   # 3 hızlı, 4 yavaş ünite
        "parametreler": {
            **VARSAYILAN_PARAMETRELER,
            "hizli_sarj_sayisi": 3,
            "yavas_sarj_sayisi": 4,
        }
    },
]

# ─────────────────────────────────────────────
# YARDIMCI: KAYIT KLASÖRÜ
# ─────────────────────────────────────────────

GRAFIK_KLASORU = "grafik_ciktilari"

# ─────────────────────────────────────────────
# ANA FONKSİYON
# ─────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  ELEKTRİKLİ ARAÇ ŞARJ İSTASYONU SİMÜLASYONU")
    print("  Benzetim Programları Dersi - Vize Projesi")
    print("=" * 60)

    # Tüm senaryo sonuçlarını tut
    tum_senaryo_sonuclari = []

    for senaryo in SENARYOLAR:
        ad = senaryo["ad"].replace("\n", " ")  # Konsol için tek satır
        print(f"\n⚙️  Çalıştırılıyor: {ad} ...")

        # Simülasyonu çalıştır
        df_araclar, df_kuyruk = simulasyonu_calistir(senaryo["parametreler"])

        # Metrikleri hesapla
        metrikler = metrikleri_hesapla(df_araclar, df_kuyruk, senaryo["parametreler"])

        # Konsola yazdır
        metrikleri_yazdir(metrikler, senaryo_adi=ad)

        # Senaryo kaydını sakla
        tum_senaryo_sonuclari.append({
            "ad": senaryo["ad"],
            "metrikler": metrikler,
            "df_araclar": df_araclar,
            "df_kuyruk": df_kuyruk,
            "parametreler": senaryo["parametreler"]
        })

    # ── Varsayılan senaryo (Senaryo 2) için grafikler ──
    varsayilan = tum_senaryo_sonuclari[1]
    tum_grafikleri_olustur(
        varsayilan["df_araclar"],
        varsayilan["df_kuyruk"],
        varsayilan["parametreler"],
        senaryo_sonuclari=tum_senaryo_sonuclari,
        kayit_klasoru=GRAFIK_KLASORU
    )

    # ── Senaryo karşılaştırma tablosu (konsol) ──
    senaryo_tablosu_yazdir(tum_senaryo_sonuclari)

    # ── Pandas DataFrame olarak özet ──
    ozet_df = senaryo_df_olustur(tum_senaryo_sonuclari)
    ozet_df["Senaryo"] = ozet_df["Senaryo"].str.replace("\n", " ")  # temizle
    print("\n📋 ÖZET DATAFRAME (pandas):")
    print(ozet_df.to_string(index=False))

    # ── CSV olarak kaydet ──
    csv_yolu = os.path.join(GRAFIK_KLASORU, "senaryo_ozet.csv")
    os.makedirs(GRAFIK_KLASORU, exist_ok=True)
    ozet_df.to_csv(csv_yolu, index=False, encoding="utf-8-sig")
    print(f"\n  Özet tablo kaydedildi: {csv_yolu}")

    # ── Varsayılan senaryo araç kayıtları ──
    df_araclar_goster = varsayilan["df_araclar"].copy()
    print("\n🚗 ARAÇ KAYITLARI (ilk 10 satır - Senaryo 2):")
    print(df_araclar_goster.head(10).to_string(index=False))

    print("\n✅ Simülasyon tamamlandı!")
    print(f"   Grafikler: '{GRAFIK_KLASORU}/' klasöründe")
    print(f"   CSV özet : '{csv_yolu}'")
    print("   Dashboard için: streamlit run app.py\n")


if __name__ == "__main__":
    main()
