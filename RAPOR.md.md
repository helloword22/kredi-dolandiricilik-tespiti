# Veri Keşif Raporu

BST401 Bitirme Projesi – Emir Yamak

Kod ve çıktılar: <https://github.com/helloword22/bst401-dolandiricilik-tespiti>

Veri: Avrupa kredi kartı veri seti (Kaggle, mlg-ulb). Sayılar `veri_kesfi.py` ile hesaplanmıştır; tohum 42.

## 1. Sınıf dağılımı ve tekrar kayıtlar

| Veri | İşlem | Dolandırıcılık | Oran |
|---|---:|---:|---:|
| Ham veri | 284.807 | 492 | %0,173 |
| Silinen tekrarlar | 1.081 | 19 | – |
| Temiz veri | 283.726 | 473 | %0,167 |

Eksik değer yoktur. Bütün sütunları aynı olan kayıtlar tekrar sayılmış ve bölmeden önce silinmiştir. Veride işlem numarası bulunmadığı için bunların gerçek tekrar olduğu bir varsayımdır.

## 2. Bölmeler ve test dönemindeki dolandırıcılık sayısı

| Küme | Rastgele: işlem | Rastgele: dolandırıcılık | Kronolojik: işlem | Kronolojik: dolandırıcılık | Kronolojik: saat |
|---|---:|---:|---:|---:|---:|
| Eğitim | 198.608 | 331 (%0,167) | 198.607 | 366 (%0,184) | 0–36,92 |
| Doğrulama | 42.558 | 71 (%0,167) | 42.558 | 55 (%0,129) | 36,92–42,03 |
| Test | 42.560 | 71 (%0,167) | 42.561 | 52 (%0,122) | 42,03–48 |

**Yorum.** Kronolojik test kümesinde yalnızca 52 dolandırıcılık bulunduğu için tek bir recall değerine güvenmiyorum; beş işlemi fazladan kaçırmak bile recall'ı yaklaşık 10 puan düşürür. Bu yüzden test kümesinden 2.000 bootstrap örneklemesi oluşturup recall ve PR-AUC'yi %95 güven aralığıyla raporlayacağım. Böylece performansı tek bir sayıyla değil, belirsizliğiyle birlikte değerlendireceğim.

## 3. Zaman

![Saatlere göre işlem ve dolandırıcılık sayıları](cikti/zaman.png)

| Saatler | İşlem | Dolandırıcılık | Oran |
|---|---:|---:|---:|
| İşlemlerin azaldığı saatler (1–6 ve 25–30) | 20.277 | 118 | %0,58 |
| Diğer saatler | 263.449 | 355 | %0,13 |

**Yorum.** İşlemlerin azaldığı saatlerde (muhtemelen gece) dolandırıcılık oranı %0,58, diğer saatlerde %0,13'tür; yani bu saatlerdeki bir işlem yaklaşık 4,3 kat daha risklidir. Kronolojik bölmede bu saatlerin tamamı eğitim kümesinde kalmıştır. Eğitimdeki oranın %0,18, testtekinin %0,12 olmasının nedenlerinden biri budur. Bu yüzden rastgele ve kronolojik bölmenin sonuçlarını karşılaştırırken test kümelerinin farklı oranlarını da belirteceğim.

## 4. Tutar

![İşlem tutarının sınıflara göre dağılımı](cikti/tutar.png)

Dolandırıcılıkların ortanca tutarı 9,82 avro, ortalaması 123,87 avrodur. Normal işlemlerde bu değerler 22,00 ve 88,41 avrodur.

| Dolandırıcılık tutarı | Sayı | Sayıdaki pay | Toplam tutar (avro) | Tutardaki pay |
|---|---:|---:|---:|---:|
| 10 avro ve altı | 238 | %50,3 | 449,31 | %0,8 |
| 10–100 avro | 110 | %23,3 | 6.407,15 | %10,9 |
| 100 avro üstü | 125 | %26,4 | 51.734,93 | %88,3 |

**Yorum.** Maliyet formülümde kaçırılan bir dolandırıcılığın maliyeti kendi tutarıdır. Bu yüzden formül en çok 100 avro üstündeki işlemlere ağırlık verir: sayıca %26 olan bu grup, toplam tutarın %88'ini oluşturur. Model yalnızca bu grubu yakalasa recall %26'da kalır, ama kaybın %88'i önlenir. Yüksek tutarlı işlemleri yakalamak kaybı azaltır, yüksek recall anlamına gelmez; bu yüzden modelleri hem recall hem toplam maliyetle değerlendireceğim.

**Sınırlılık.** 25 dolandırıcılığın tutarı 0'dır. Formülde bunları kaçırmanın maliyeti de 0 olur.

## 5. Sızıntı kontrolleri

| Kontrol | Rastgele | Kronolojik |
|---|---|---|
| Satırların tamamı kümelere dağıldı | Geçti | Geçti |
| Bir satır iki kümede yer almıyor | Geçti | Geçti |
| Kümeler arasında birebir aynı kayıt yok | Geçti | Geçti |
| Eğitim, doğrulama ve test zaman sırasında | – | Geçti |

## Yapay zekâ kullanımı

Kodun ilk sürümünü Claude (Opus 5.6) yazdı. Emir Yamak kodu kendi bilgisayarında çalıştırdı. Yorumlar, Emir'in Claude'un sorularına ilettiği yanıtlardan oluşturuldu; Emir bu yanıtları hazırlarken ChatGPT'den de yararlandı. Claude yorumların dilini düzeltti, eksiklerini tamamladı ve hatalı yerlerini değiştirdi. Tabloları ve sınırlılıkları Claude yazdı.
