import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# SABİT AYARLAR (Döviz, Vergi ve Piyasa Sınırları)
# ==========================================
INR_TO_TRY = 0.5362
INDIA_GST = 0.18
TURKEY_VAT = 0.20
NORMAL_KATSAYI = 1.15
DUSUK_ORAN = 0.92
YUKSEK_ORAN = 1.08

TURKIYE_RAM_ARALIKLARI = {
    8: (18000, 66000),
    12: (34000, 227000),
    16: (30000, 237000),
    24: (46000, 229000),
    32: (54000, 275000),
    64: (93000, 443000),
    128: (185000, 926000),
}


def veri_temizle(df: pd.DataFrame) -> pd.DataFrame:
    """Fiyat ve RAM sütunlarını sayısala çevirir, eksikleri ve 48 GB aykırı değerini çıkarır."""
    veri = df.copy()
    veri["price_inr"] = pd.to_numeric(veri["price"], errors="coerce")
    veri["ram(GB)"] = pd.to_numeric(veri["ram(GB)"], errors="coerce")

    veri = veri.dropna(subset=["price_inr", "ram(GB)"]).copy()
    veri = veri[veri["price_inr"] > 0].copy()
    veri = veri[veri["ram(GB)"] != 48].reset_index(drop=True)
    return veri


def fiyat_yuvarla(fiyat, adim: int = 500):
    """Fiyatı (tek sayı veya Pandas Series) belirtilen TL basamağına yuvarlar."""
    return np.round(fiyat / adim) * adim


def try_baz_fiyat_hesapla(price_inr, inr_to_try=INR_TO_TRY, india_gst=INDIA_GST, turkey_vat=TURKEY_VAT):
    """Hindistan GST vergisini çıkarıp kur çevirisi ve Türkiye KDV'sini ekler."""
    return price_inr / (1 + india_gst) * inr_to_try * (1 + turkey_vat)


def turkiye_fiyat_tahmin_et(df: pd.DataFrame) -> pd.DataFrame:
    """Vergi dönüşümü, pazar katsayısı, RAM fiyat sınırları (clip) ve yuvarlama uygular."""
    veri = df.copy()

    veri["price_try_base"] = try_baz_fiyat_hesapla(veri["price_inr"])
    veri["price_try_estimated_raw"] = veri["price_try_base"] * NORMAL_KATSAYI
    veri["calibration_status"] = "RAM fiyat aralığı bulunamadı"

    for ram, (min_fiyat, max_fiyat) in TURKIYE_RAM_ARALIKLARI.items():
        maske = veri["ram(GB)"] == ram
        veri.loc[maske, "price_try_estimated_raw"] = (
            veri.loc[maske, "price_try_estimated_raw"].clip(lower=min_fiyat, upper=max_fiyat)
        )
        veri.loc[maske, "calibration_status"] = "Türkiye RAM fiyat aralığıyla sınırlandırıldı"

    veri["price_try_low"] = veri["price_try_estimated_raw"] * DUSUK_ORAN
    veri["price_try_high"] = veri["price_try_estimated_raw"] * YUKSEK_ORAN

    for ram, (min_fiyat, max_fiyat) in TURKIYE_RAM_ARALIKLARI.items():
        maske = veri["ram(GB)"] == ram
        veri.loc[maske, "price_try_low"] = veri.loc[maske, "price_try_low"].clip(lower=min_fiyat)
        veri.loc[maske, "price_try_high"] = veri.loc[maske, "price_try_high"].clip(upper=max_fiyat)

    veri["price_try_low"] = fiyat_yuvarla(veri["price_try_low"])
    veri["price_try_estimated"] = fiyat_yuvarla(veri["price_try_estimated_raw"])
    veri["price_try_high"] = fiyat_yuvarla(veri["price_try_high"])
    veri["price"] = veri["price_try_estimated"]
    return veri


def ram_ozet_tablosu_olustur(df: pd.DataFrame) -> pd.DataFrame:
    """Sadece tanımlı Türkiye RAM aralıkları için fiyat özet tablosu üretir."""
    ram_analiz = df[df["ram(GB)"].isin(TURKIYE_RAM_ARALIKLARI.keys())].copy()

    ram_fiyat = ram_analiz.groupby("ram(GB)").agg(
        average_price=("price", "mean"),
        median_price=("price", "median"),
        lowest_price=("price", "min"),
        highest_price=("price", "max"),
        laptop_count=("price", "count"),
    ).reset_index()

    for sutun in ["average_price", "median_price", "lowest_price", "highest_price"]:
        ram_fiyat[sutun] = fiyat_yuvarla(ram_fiyat[sutun])

    return ram_fiyat


def grafik_ve_dosyalari_kaydet(veri: pd.DataFrame, ram_fiyat: pd.DataFrame, klasor_adi: str = "sonuc"):
    """RAM grafiğini ve çıktı CSV dosyalarını belirtilen klasöre kaydeder."""
    klasor = Path(klasor_adi)
    klasor.mkdir(exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(
        ram_fiyat["ram(GB)"].astype(int).astype(str) + " GB",
        ram_fiyat["average_price"],
        color="teal",
    )
    ax.set_xlabel("RAM Kapasitesi")
    ax.set_ylabel("Ortalama Tahmini Fiyat (TL)")
    ax.set_title("Türkiye Oyuncu Laptopları RAM Kapasitesine Göre Ortalama Fiyat")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(klasor / "ram_ortalama_fiyat.png", dpi=160)
    plt.show()

    ram_fiyat.to_csv(klasor / "ram_fiyat_tablosu.csv", index=False)
    veri.to_csv(klasor / "kullanilan_veri.csv", index=False)


if __name__ == "__main__":
    ham_veri = pd.read_csv("final_cleaned_dataset.csv")
    temiz_veri = veri_temizle(ham_veri)
    tahmin_veri = turkiye_fiyat_tahmin_et(temiz_veri)
    ram_tablosu = ram_ozet_tablosu_olustur(tahmin_veri)
    print(ram_tablosu.to_string(index=False))
    grafik_ve_dosyalari_kaydet(tahmin_veri, ram_tablosu)
