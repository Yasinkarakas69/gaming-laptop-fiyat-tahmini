import math
import pandas as pd
import pytest

from fiyat_tahmin import (
    TURKIYE_RAM_ARALIKLARI,
    fiyat_yuvarla,
    ram_ozet_tablosu_olustur,
    try_baz_fiyat_hesapla,
    turkiye_fiyat_tahmin_et,
    veri_temizle,
)


def ornek_ham_veri():
    """Testlerde kullanılan küçük örnek veri seti."""
    return pd.DataFrame({
        "name": ["Laptop A", "Laptop B", "Laptop C", "Laptop D", "Laptop E", "Laptop F"],
        "ram(GB)": [8, 16, 48, 96, 16, None],
        "price": [10000, 100000, 150000, 500000, "gecersiz", 80000],
    })


def test_t1_veri_temizleme_48gb_ve_eksik_silme():
    """T1: Eksik/geçersiz satırlar ve 48 GB aykırı değeri silinmeli."""
    sonuc = veri_temizle(ornek_ham_veri())
    assert 48 not in sonuc["ram(GB)"].values
    assert len(sonuc) == 3  # Laptop A (8GB), Laptop B (16GB), Laptop D (96GB)
    assert sonuc["price_inr"].isna().sum() == 0


def test_t2_negatif_ve_sifir_fiyat_temizleme():
    """T2: Sıfır veya negatif fiyatlı hatalı kayıtlar temizlenmeli."""
    df = pd.DataFrame({
        "name": ["Gecerli", "Sifir", "Negatif"],
        "ram(GB)": [16, 16, 16],
        "price": [90000, 0, -5000],
    })
    sonuc = veri_temizle(df)
    assert len(sonuc) == 1
    assert sonuc.loc[0, "name"] == "Gecerli"


def test_t3_try_baz_fiyat_donusumu():
    """T3: %18 GST çıkarma, kur çevirisi ve %20 KDV ekleme formülü doğru olmalı."""
    hesaplanan = try_baz_fiyat_hesapla(118000)
    beklenen = 118000 / 1.18 * 0.5362 * 1.20
    assert math.isclose(hesaplanan, beklenen, rel_tol=1e-6)


def test_t4_fiyat_yuvarlama_500tl():
    """T4: Fiyatlar hem tekil sayıda hem Series üzerinde 500 TL katlarına yuvarlanmalı."""
    assert fiyat_yuvarla(34240) == 34000
    assert fiyat_yuvarla(34260) == 34500
    seri = pd.Series([18100, 18400, 42749])
    yuvarlanmis = fiyat_yuvarla(seri).tolist()
    assert yuvarlanmis == [18000, 18500, 42500]


def test_t5_turkiye_ram_sinir_kalibrasyonu():
    """T5: Aşırı düşük ve aşırı yüksek tahminler Türkiye RAM sınırları içinde kalmalı."""
    df = pd.DataFrame({
        "name": ["Cok Ucuz 8GB", "Cok Pahali 8GB", "Normal 16GB"],
        "ram(GB)": [8, 8, 16],
        "price": [1000, 500000, 100000],
    })
    temiz = veri_temizle(df)
    sonuc = turkiye_fiyat_tahmin_et(temiz)

    min_8, max_8 = TURKIYE_RAM_ARALIKLARI[8]
    assert sonuc.loc[0, "price_try_estimated"] == min_8
    assert sonuc.loc[0, "price_try_low"] >= min_8
    assert sonuc.loc[1, "price_try_estimated"] == max_8
    assert sonuc.loc[1, "price_try_high"] <= max_8
    assert (sonuc["price_try_low"] <= sonuc["price_try_estimated"]).all()
    assert (sonuc["price_try_estimated"] <= sonuc["price_try_high"]).all()


def test_t6_tanimsiz_ram_etiketi_ve_tablo_disi():
    """T6: Türkiye aralığı olmayan 96 GB RAM işaretlenmeli ve özet tabloya alınmamalı."""
    temiz = veri_temizle(ornek_ham_veri())
    tahmin = turkiye_fiyat_tahmin_et(temiz)
    satir_96 = tahmin[tahmin["ram(GB)"] == 96].iloc[0]
    assert satir_96["calibration_status"] == "RAM fiyat aralığı bulunamadı"

    tablo = ram_ozet_tablosu_olustur(tahmin)
    assert 96 not in tablo["ram(GB)"].values
    assert set(tablo["ram(GB)"].astype(int)) == {8, 16}


def test_t7_ram_ozet_tablosu_sutunlar_ve_yuvarlama():
    """T7: RAM özet tablosu beklenen sütunları içermeli ve fiyatlar 500 TL katı olmalı."""
    df = pd.DataFrame({
        "name": ["L1", "L2", "L3"],
        "ram(GB)": [16, 16, 32],
        "price": [90000, 110000, 160000],
    })
    tahmin = turkiye_fiyat_tahmin_et(veri_temizle(df))
    tablo = ram_ozet_tablosu_olustur(tahmin)

    beklenen_sutunlar = {
        "ram(GB)", "average_price", "median_price",
        "lowest_price", "highest_price", "laptop_count"
    }
    assert beklenen_sutunlar.issubset(set(tablo.columns))
    for sutun in ["average_price", "median_price", "lowest_price", "highest_price"]:
        assert (tablo[sutun] % 500 == 0).all()
