# Elektrikli Araç Şarj İstasyonu Yoğunluk Simülasyonu

> **Benzetim Programları Dersi – Vize Projesi**
> Öğrenci: Nihal KEMER | No: 22430070004

---

## Proje Özeti

Bu proje, bir elektrikli araç (EV) şarj istasyonunun gün boyunca nasıl çalıştığını **SimPy** olay tabanlı simülasyon kütüphanesiyle modellemektedir. Araçların istasyona geliş zamanları, batarya seviyeleri, şarj tipi tercihleri ve bekleme davranışları simüle edilmektedir. Farklı kapasite senaryoları karşılaştırılarak en uygun ünite dağılımı analiz edilmektedir.

---

## Proje Yapısı

```
ev_charging_simulation/
│
├── simulation.py          # SimPy simülasyon motoru
├── utils.py               # Metrik hesaplama ve grafik fonksiyonları
├── main.py                # Ana çalıştırıcı & senaryo analizi
├── app.py                 # Streamlit interaktif dashboard
├── requirements.txt       # Gerekli Python paketleri
└── README.md              # Bu dosya
```

---

## Kurulum

### 1. Python Sürümü
Python 3.8 veya üzeri gereklidir.

### 2. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

ya da tek tek:
```bash
pip install simpy pandas matplotlib streamlit
```

---

## Çalıştırma

### Terminal Simülasyonu (Grafikler + Metrikler)
```bash
python main.py
```

Bu komut:
- 3 farklı senaryoyu sırayla çalıştırır
- Konsola metrikleri yazdırır
- `grafik_ciktilari/` klasörüne 6 grafik kaydeder
- `grafik_ciktilari/senaryo_ozet.csv` dosyasını oluşturur

### Streamlit Dashboard (İnteraktif Arayüz)
```bash
streamlit run app.py
```

Tarayıcı otomatik açılır. Sol panelden parametreler ayarlanıp simülasyon başlatılabilir.

---

## Simülasyon Parametreleri

| Parametre | Varsayılan | Açıklama |
|---|---|---|
| `hizli_sarj_sayisi` | 2 | Hızlı şarj ünitesi sayısı |
| `yavas_sarj_sayisi` | 3 | Yavaş şarj ünitesi sayısı |
| `sim_suresi` | 720 dk | Simülasyon süresi (12 saat) |
| `ort_gelis_araligi` | 7 dk | Ortalama araç geliş aralığı |
| `maks_bekleme` | 15 dk | Kuyrukta maksimum bekleme süresi |
| `hizli_sarj_gucu` | 50 kW | Hızlı şarj gücü |
| `yavas_sarj_gucu` | 11 kW | Yavaş şarj gücü |
| `hizli_sarj_esigi` | %30 | Bu seviyenin altı hızlı şarj ister |
| `hedef_batarya` | %80 | Şarj tamamlanma hedefi |
| `seed` | 42 | Rastgelelik için sabit değer |

---

## Senaryolar

| Senaryo | Hızlı Ünite | Yavaş Ünite |
|---|---|---|
| Senaryo 1 | 1 | 2 |
| Senaryo 2 | 2 | 3 |
| Senaryo 3 | 3 | 4 |

---

## Üretilen Grafikler

1. **kuyruk_uzunlugu.png** – Zaman içinde kuyruk uzunluğu
2. **doluluk_orani.png** – İstasyon doluluk oranı (hızlı/yavaş)
3. **sarj_tipi_kullanim.png** – Şarj tipi kullanım sayısı
4. **durum_dagilimi.png** – Şarj edilen / terk eden araç oranı
5. **senaryo_bekleme.png** – Senaryo karşılaştırması: bekleme süresi
6. **senaryo_arac_kaybi.png** – Senaryo karşılaştırması: araç kaybı

---

## Kullanılan Teknolojiler

- **SimPy** – Olay tabanlı süreç simülasyonu
- **pandas** – Veri analizi ve DataFrame
- **matplotlib** – Grafik üretimi
- **Streamlit** – Web tabanlı interaktif dashboard

---

## Örnek Çıktı

```
==================================================
  ELEKTRİKLİ ARAÇ ŞARJ İSTASYONU SİMÜLASYONU
  Benzetim Programları Dersi - Vize Projesi
==================================================

⚙️  Çalıştırılıyor: Senaryo 1 (1H+2Y) ...

==================================================
📊 Senaryo 1 (1H+2Y) SONUÇLARI
==================================================
  Toplam Araç                    : 98
  Şarj Edilen                    : 74
  Ayrılan (Bekleme Sınırı)       : 24
  Ort. Bekleme Süresi (dk)       : 9.73
  ...
```
