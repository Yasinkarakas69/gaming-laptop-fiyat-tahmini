# Oyuncu Bilgisayarı Fiyat Tahmin Modeli

**Araştırma Yöntem ve Teknikleri | Final Projesi**  
**Öğrenci:** Yasin • **Program:** Marmara Üniversitesi, Bilgisayar Programcılığı (UZEM)

Bu proje; Kaggle kaynaklı *Gaming Laptop Dataset* (`final_cleaned_dataset.csv`) veri setini temizleyip Hindistan Rupisi (INR) cinsindeki fiyatları vergi ve döviz dönüşümleriyle Türkiye pazarına uyarlayan, Türkiye RAM fiyat aralıklarına göre kural tabanlı kalibrasyon yapan ve **PyTest** ile doğrulanan modüler bir Python analiz çalışmasıdır. Veri araştırması, UML tasarımı, kodlama, kalibrasyon ve yazılım testleri bireysel olarak yürütülmüştür.

> Ham veri seti (`final_cleaned_dataset.csv`) ve cihaz bazlı işlenmiş çıktı (`sonuc/kullanilan_veri.csv`) depo kuralları gereği GitHub'a yüklenmemiştir.

---

## Yöntem ve Hesaplama Akışı

1. **Veri Temizleme (`veri_temizle`):** `price` ve `ram(GB)` sütunları sayısal tipe çevrilir; eksik, sıfır veya negatif fiyatlı satırlar ile 48 GB RAM'e sahip tekil aykırı kayıt çıkarılır. `346` ham kayıttan **`345` temiz cihaz** (`16` özgün sütun, `price_inr` eklendikten sonra `17` sütun; eksik değer yok) elde edilir.
2. **Vergi ve Kur Dönüşümü (`try_baz_fiyat_hesapla`):** Hindistan `%18` GST vergisi düşülür, `0.5362` INR/TRY kuru ile Türk Lirasına çevrilir ve Türkiye `%20` KDV eklenir:
   ```text
   baz_fiyat_try = (price_inr / 1.18) * 0.5362 * 1.20
   ```
3. **Pazar Kalibrasyonu ve Yuvarlama (`turkiye_fiyat_tahmin_et`, `fiyat_yuvarla`):** Baz fiyat `1.15` normal pazar katsayısıyla çarpılır (`0.92` düşük ve `1.08` yüksek bant oranlarıyla alt/üst aralık hesaplanır), `TURKIYE_RAM_ARALIKLARI` (8, 12, 16, 24, 32, 64, 128 GB) sınırlarına `.clip()` ile oturtulur ve tüm değerler `500 TL` katlarına yuvarlanır.
4. **Özetleme ve Görselleştirme (`ram_ozet_tablosu_olustur`, `grafik_ve_dosyalari_kaydet`):** Yalnızca Türkiye RAM aralığı tanımlı **`344` cihaz** üzerinden özet tablo ve sütun grafiği üretilerek `sonuc/` klasörüne kaydedilir.

---

## Depo Yapısı

```text
.
├── laptop_fiyat_tahmin_modeli.ipynb  # Veri analizi, görselleştirme ve PyTest Colab defteri
├── fiyat_tahmin.py                   # Veri temizleme, dönüşüm, kalibrasyon ve çıktı modülü
├── test_fiyat_tahmin.py              # 7 senaryolu (T1–T7) PyTest birim test dosyası
├── requirements.txt                  # Gerekli Python kütüphaneleri
├── .gitignore                        # Depo dışı tutulan veri ve önbellek dosyaları
├── use_case.png                      # Use Case UML diyagramı
├── class.png                         # Class UML diyagramı
├── activity.png                      # Activity UML diyagramı
├── README.md                         # Proje dokümantasyonu
└── sonuc/
    ├── ram_fiyat_tablosu.csv         # RAM kapasitesine göre özet fiyat tablosu
    └── ram_ortalama_fiyat.png        # RAM kapasitesine göre ortalama fiyat grafiği
```

---

## Kurulum ve Çalıştırma

Gerekli paketleri kurun:

```bash
pip install -r requirements.txt
```

Birim testlerini çalıştırın (örnek veri setiyle çalıştığı için ham CSV dosyası gerektirmez):

```bash
pytest -v test_fiyat_tahmin.py
```

Tam veri analizini ve grafik/tablo üretimini çalıştırmak için Kaggle'dan alınan `final_cleaned_dataset.csv` dosyasını proje ana dizinine koyup şu komutu çalıştırın:

```bash
python fiyat_tahmin.py
```

Çalıştırılmış analiz çıktılarını ve test günlüklerini doğrudan `laptop_fiyat_tahmin_modeli.ipynb` dosyasında da inceleyebilirsiniz.

---

## Analiz Bulguları

* **Genel Özet (`345` temiz cihaz):** Hindistan ortalaması **181.016,58 INR**; Türkiye tahmini genel ortalaması **112.305,80 TL**, en düşük **37.500 TL**, en yüksek **501.500 TL** olarak hesaplanmıştır.
* **Dağılım:** Veri setinin **%67,2'si** (`232` cihaz) 16 GB RAM grubundadır.
* **Kapsam Dışı ve Sınırlılıklar:** Türkiye RAM aralığı tanımlanmayan `1` adet 96 GB RAM'li cihaz (*MSI Titan 18 HX AI A2XWIG Gaming Laptop*, `313.500 TL`) `RAM fiyat aralığı bulunamadı` olarak işaretlenip aşağıdaki tablo ve grafikten hariç tutulmuştur. 128 GB grubunda yalnızca `1` cihaz bulunduğundan bu değer genelleyici kabul edilmemiştir. İşlemci (CPU) ve ekran kartı (VRAM) gibi bileşenler grafiğe dahil edilmediğinden RAM kapasitesi ile fiyatın birlikte artması tek başına nedensellik kanıtı oluşturmaz.

### RAM Kapasitesine Göre Türkiye Tahmini Fiyat Tablosu (`344` cihaz)

| RAM (GB) | Ortalama Fiyat (TL) | Medyan Fiyat (TL) | En Düşük (TL) | En Yüksek (TL) | Cihaz Sayısı |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 8 | 57.000 | 57.000 | 37.500 | 66.000 | 18 |
| 12 | 67.000 | 66.000 | 59.500 | 81.500 | 9 |
| 16 | 89.000 | 81.000 | 45.000 | 219.500 | 232 |
| 24 | 106.500 | 97.000 | 59.500 | 198.000 | 25 |
| 32 | 197.500 | 200.500 | 85.500 | 275.000 | 51 |
| 64 | 365.500 | 395.000 | 219.500 | 443.000 | 8 |
| 128 | 501.500 | 501.500 | 501.500 | 501.500 | 1 |

![Türkiye Oyuncu Laptopları RAM Kapasitesine Göre Ortalama Fiyat](sonuc/ram_ortalama_fiyat.png)

---

## Yazılım Testleri (PyTest)

`test_fiyat_tahmin.py` dosyasındaki 7 senaryo Google Colab ortamında (Python `3.13.18`, pytest `9.2.0`) **`7 passed in 0.83s`** sonucuyla tamamlanmıştır.

| Test | Test Fonksiyonu | Doğrulanan Kural | Durum |
| :---: | :--- | :--- | :---: |
| T1 | `test_t1_veri_temizleme_48gb_ve_eksik_silme` | Eksik/geçersiz satırlar ve 48 GB aykırı değeri silinir | PASSED |
| T2 | `test_t2_negatif_ve_sifir_fiyat_temizleme` | Sıfır veya negatif fiyatlı kayıtlar çıkarılır | PASSED |
| T3 | `test_t3_try_baz_fiyat_donusumu` | %18 GST çıkarma, kur çevirisi ve %20 KDV formülü doğrulanır | PASSED |
| T4 | `test_t4_fiyat_yuvarlama_500tl` | Tekil sayı ve Pandas Series 500 TL katlarına yuvarlanır | PASSED |
| T5 | `test_t5_turkiye_ram_sinir_kalibrasyonu` | Tahmin ve alt/üst bant değerleri Türkiye RAM sınırlarında kalır | PASSED |
| T6 | `test_t6_tanimsiz_ram_etiketi_ve_tablo_disi` | 96 GB RAM işaretlenir ve özet tabloya alınmaz | PASSED |
| T7 | `test_t7_ram_ozet_tablosu_sutunlar_ve_yuvarlama` | Özet tablo beklenen sütunları ve 500 TL katlarını üretir | PASSED |

---

## UML Diyagramları

### Use Case Diyagramı
![Use Case Diyagramı](use_case.png)

### Class Diyagramı
![Class Diyagramı](class.png)

### Activity Diyagramı
![Activity Diyagramı](activity.png)
