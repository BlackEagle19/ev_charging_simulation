# simulation.py
# Elektrikli Araç Şarj İstasyonu Simülasyonu - Ana Simülasyon Motoru
# SimPy kütüphanesi kullanılarak olay tabanlı simülasyon yapılmaktadır.

import simpy
import random
import pandas as pd

# ─────────────────────────────────────────────
# SABİTLER / VARSAYILAN PARAMETRELER
# ─────────────────────────────────────────────

VARSAYILAN_PARAMETRELER = {
    "hizli_sarj_sayisi": 2,          # Hızlı şarj ünitesi sayısı
    "yavas_sarj_sayisi": 3,          # Yavaş şarj ünitesi sayısı
    "sim_suresi": 720,               # Simülasyon süresi (dakika) = 12 saat
    "ort_gelis_araligi": 7,          # Araçlar arasındaki ortalama süre (dakika)
    "maks_bekleme": 15,              # Kuyrukta beklenecek maksimum süre (dakika)
    "hizli_sarj_gucu": 50,           # Hızlı şarj gücü (kW)
    "yavas_sarj_gucu": 11,           # Yavaş şarj gücü (kW)
    "batarya_min": 10,               # Araçların minimum batarya yüzdesi
    "batarya_maks": 80,              # Araçların maksimum batarya yüzdesi
    "hizli_sarj_esigi": 30,          # Bu seviyenin altındaki araçlar hızlı şarj ister (%)
    "hedef_batarya": 80,             # Şarj hedefi (%)
    "seed": 42                       # Rastgelelik için sabit seed
}


# ─────────────────────────────────────────────
# ŞARJ SÜRESİ HESAPLAMA
# ─────────────────────────────────────────────

def sarj_suresi_hesapla(mevcut_batarya, hedef_batarya, sarj_gucu, arac_kapasitesi=60):
    """
    Şarj süresini dakika cinsinden hesaplar.
    
    Formül: Gerekli enerji (kWh) / Şarj gücü (kW) * 60 dakika
    Varsayılan araç batarya kapasitesi 60 kWh olarak alınmıştır.
    """
    eksik_yuzde = hedef_batarya - mevcut_batarya       # Eksik batarya yüzdesi
    gerekli_kwh = (eksik_yuzde / 100) * arac_kapasitesi  # kWh cinsinden enerji
    sure_saat = gerekli_kwh / sarj_gucu                # Saat cinsinden süre
    sure_dakika = sure_saat * 60                       # Dakikaya çevir
    # Batarya zaten hedefe ulaşmışsa veya aşmışsa en az 1 dakika şarj yap
    return max(1.0, round(sure_dakika, 2))


# ─────────────────────────────────────────────
# ARAÇ SİMÜLASYONU
# ─────────────────────────────────────────────

def arac_sureci(env, arac_id, batarya, parametreler, hizli_uniteler, yavas_uniteler, kayitlar):
    """
    Her aracın simülasyon ortamındaki davranışını tanımlar.
    
    - Batarya düşükse hızlı şarj, değilse yavaş şarj tercih eder.
    - Uygun ünite doluysa kuyruğa girer.
    - Maksimum bekleme süresini aşarsa ayrılır.
    """
    gelis_zamani = env.now  # Aracın istasyona geldiği an

    # Batarya düşük ise hızlı şarj, değilse yavaş şarj
    if batarya < parametreler["hizli_sarj_esigi"]:
        sarj_tipi = "hizli"
        sarj_gucu = parametreler["hizli_sarj_gucu"]
        uniteler = hizli_uniteler
    else:
        sarj_tipi = "yavas"
        sarj_gucu = parametreler["yavas_sarj_gucu"]
        uniteler = yavas_uniteler

    # Şarj ünitesi talep et (kuyruğa gir veya hemen al)
    talep = uniteler.request()
    bekleme_baslangic = env.now

    # Maksimum bekleme ile birlikte bekle
    sonuc = yield talep | env.timeout(parametreler["maks_bekleme"])

    bekleme_suresi = env.now - bekleme_baslangic

    if talep in sonuc:
        # Araç üniteye kabul edildi → şarj başlıyor
        sarj_suresi = sarj_suresi_hesapla(
            batarya,
            parametreler["hedef_batarya"],
            sarj_gucu
        )
        yield env.timeout(sarj_suresi)      # Şarj süresi kadar bekle
        uniteler.release(talep)             # Üniteyi serbest bırak

        # Olay kaydını ekle
        kayitlar.append({
            "arac_id": arac_id,
            "gelis_zamani": round(gelis_zamani, 2),
            "batarya_seviyesi": batarya,
            "sarj_tipi": sarj_tipi,
            "bekleme_suresi": round(bekleme_suresi, 2),
            "sarj_suresi": round(sarj_suresi, 2),
            "sistemde_kalma": round(bekleme_suresi + sarj_suresi, 2),
            "durum": "sarj_edildi"
        })
    else:
        # Araç maksimum bekleme süresini aştı → ayrılıyor
        uniteler.release(talep)  # Talebi iptal et

        kayitlar.append({
            "arac_id": arac_id,
            "gelis_zamani": round(gelis_zamani, 2),
            "batarya_seviyesi": batarya,
            "sarj_tipi": sarj_tipi,
            "bekleme_suresi": round(bekleme_suresi, 2),
            "sarj_suresi": 0,
            "sistemde_kalma": round(bekleme_suresi, 2),
            "durum": "ayrildi"
        })


# ─────────────────────────────────────────────
# ARAÇ ÜRETİCİ (GENERATOR)
# ─────────────────────────────────────────────

def arac_uretici(env, parametreler, hizli_uniteler, yavas_uniteler, kayitlar, kuyruk_kayitlari):
    """
    Simülasyon boyunca belirli aralıklarla rastgele araçlar üretir.
    Exponential dağılım ile gerçekçi geliş aralıkları elde edilir.
    """
    arac_id = 0

    while True:
        # Eksponansiyel dağılıma göre sonraki araç için bekle
        bekleme = random.expovariate(1.0 / parametreler["ort_gelis_araligi"])
        yield env.timeout(bekleme)

        arac_id += 1

        # Rastgele batarya seviyesi üret
        batarya = random.randint(
            parametreler["batarya_min"],
            parametreler["batarya_maks"]
        )

        # Araç sürecini başlat (paralel çalışır)
        env.process(
            arac_sureci(env, arac_id, batarya, parametreler,
                        hizli_uniteler, yavas_uniteler, kayitlar)
        )

        # Kuyruk durumunu kaydet (anlık snapshot)
        kuyruk_kayitlari.append({
            "zaman": round(env.now, 2),
            "hizli_kuyruk": len(hizli_uniteler.queue),
            "yavas_kuyruk": len(yavas_uniteler.queue),
            "hizli_dolu": hizli_uniteler.count,
            "yavas_dolu": yavas_uniteler.count,
            "toplam_kuyruk": len(hizli_uniteler.queue) + len(yavas_uniteler.queue)
        })


# ─────────────────────────────────────────────
# SİMÜLASYONU ÇALIŞTIR
# ─────────────────────────────────────────────

def simulasyonu_calistir(parametreler=None):
    """
    Verilen parametrelerle simülasyonu çalıştırır.
    Sonuç olarak araç kayıtları ve kuyruk kayıtları DataFrames döner.
    
    Parametre verilmezse varsayılan değerler kullanılır.
    """
    if parametreler is None:
        parametreler = VARSAYILAN_PARAMETRELER.copy()

    # Tekrarlanabilir sonuçlar için seed ayarla
    random.seed(parametreler["seed"])

    # SimPy ortamı oluştur
    env = simpy.Environment()

    # Kaynaklar: Hızlı ve yavaş şarj üniteleri
    hizli_uniteler = simpy.Resource(env, capacity=parametreler["hizli_sarj_sayisi"])
    yavas_uniteler = simpy.Resource(env, capacity=parametreler["yavas_sarj_sayisi"])

    # Kayıt listeleri
    kayitlar = []           # Her araç için detaylı kayıt
    kuyruk_kayitlari = []   # Her araç gelişinde anlık kuyruk durumu

    # Araç üretici sürecini başlat
    env.process(
        arac_uretici(env, parametreler, hizli_uniteler, yavas_uniteler,
                     kayitlar, kuyruk_kayitlari)
    )

    # Simülasyonu çalıştır
    env.run(until=parametreler["sim_suresi"])

    # Sonuçları DataFrame'e çevir
    df_araclar = pd.DataFrame(kayitlar)
    df_kuyruk = pd.DataFrame(kuyruk_kayitlari)

    return df_araclar, df_kuyruk
