# Veri keşif raporu

Dosya: creditcard.csv | Tohum: 42

## 1. Sınıf dağılımı ve tekrar kayıtlar

| Veri | İşlem | Dolandırıcılık | Oran (%) |
|---|---|---|---|
| Ham | 284807 | 492 | 0.1727 |
| Silinen tekrarlar | 1081 | 19 | 1.7576 |
| Temiz | 283726 | 473 | 0.1667 |

Eksik değer sayısı: 0

## 2. Amount

| Class | count | mean | std | min | 50% | 95% | 99% | max |
|---|---|---|---|---|---|---|---|---|
| Normal | 283253.0 | 88.41 | 250.38 | 0.0 | 22.0 | 365.0 | 1018.06 | 25691.16 |
| Dolandırıcılık | 473.0 | 123.87 | 260.21 | 0.0 | 9.82 | 655.82 | 1364.14 | 2125.87 |

![Tutar](tutar.png)

Dolandırıcılıkların tutara göre dağılımı:

| Tutar (avro) | Dolandırıcılık | Toplam tutar | Sayıdaki pay (%) | Tutardaki pay (%) |
|---|---|---|---|---|
| 10 ve altı | 238 | 449.31 | 50.3 | 0.8 |
| 10-100 | 110 | 6407.15 | 23.3 | 10.9 |
| 100 üstü | 125 | 51734.93 | 26.4 | 88.3 |

Tutarı 0 olan dolandırıcılık sayısı: 25

## 3. Time

Kapsanan süre: 48.0 saat

![Zaman](zaman.png)

| Saatler | İşlem | Dolandırıcılık | Oran (%) |
|---|---|---|---|
| Sakin (1-6 ve 25-30) | 20277 | 118 | 0.5819 |
| Diğer | 263449 | 355 | 0.1348 |

## 4. Bölmeler

| Bölme | Küme | İşlem | Dolandırıcılık | Oran (%) | İlk saat | Son saat |
|---|---|---|---|---|---|---|
| Rastgele tabakalı | eğitim | 198608 | 331 | 0.1667 | 0.0 | 48.0 |
| Rastgele tabakalı | doğrulama | 42558 | 71 | 0.1668 | 0.0 | 48.0 |
| Rastgele tabakalı | test | 42560 | 71 | 0.1668 | 0.0 | 48.0 |
| Kronolojik | eğitim | 198607 | 366 | 0.1843 | 0.0 | 36.92 |
| Kronolojik | doğrulama | 42558 | 55 | 0.1292 | 36.92 | 42.03 |
| Kronolojik | test | 42561 | 52 | 0.1222 | 42.03 | 48.0 |

## 5. Sızıntı kontrolleri

| Bölme | Kontrol | Sonuç |
|---|---|---|
| Rastgele tabakalı | Satırların tamamı kümelere dağıldı | GEÇTİ |
| Rastgele tabakalı | Bir satır iki kümede yer almıyor | GEÇTİ |
| Rastgele tabakalı | Kümeler arasında birebir aynı kayıt yok | GEÇTİ |
| Kronolojik | Satırların tamamı kümelere dağıldı | GEÇTİ |
| Kronolojik | Bir satır iki kümede yer almıyor | GEÇTİ |
| Kronolojik | Kümeler arasında birebir aynı kayıt yok | GEÇTİ |
| Kronolojik | Eğitim < doğrulama < test zaman sırası | GEÇTİ |
