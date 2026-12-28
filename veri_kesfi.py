"""BST401 - Veri keşfi, bölme ve sızıntı kontrolü.
Kullanım: python veri_kesfi.py            (creditcard.csv aynı klasörde olmalı)
Çıktılar: cikti/ klasörüne rapor (md), tablolar (csv) ve grafikler (png) yazılır.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import train_test_split

TOHUM = 42
EGITIM, DOGRULAMA = 0.70, 0.15          # kalan %15 test
CIKTI = Path("cikti")
# saatlik.csv ve zaman.png incelenerek seçildi: işlemlerin en aza indiği saatler
SAKIN_SAATLER = [*range(1, 7), *range(25, 31)]


def tablo(df):
    """DataFrame'i Markdown tablosuna çevirir."""
    satir = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    satir += ["| " + " | ".join(map(str, r)) + " |" for r in df.itertuples(index=False)]
    return "\n".join(satir)


def rastgele_bol(df):
    """Tabakalı rastgele bölme: her kümede dolandırıcılık oranı aynı kalır."""
    egitim, kalan = train_test_split(df, train_size=EGITIM, stratify=df["Class"], random_state=TOHUM)
    dogrulama, test = train_test_split(kalan, train_size=DOGRULAMA / (1 - EGITIM),
                                       stratify=kalan["Class"], random_state=TOHUM)
    return {"eğitim": egitim, "doğrulama": dogrulama, "test": test}


def kronolojik_bol(df):
    """Zamana göre bölme: aynı saniyedeki işlemler iki kümeye ayrılmaz."""
    d = df.sort_values("Time", kind="stable")
    t1 = d["Time"].iloc[int(len(d) * EGITIM)]
    t2 = d["Time"].iloc[int(len(d) * (EGITIM + DOGRULAMA))]
    return {"eğitim": d[d["Time"] < t1],
            "doğrulama": d[(d["Time"] >= t1) & (d["Time"] < t2)],
            "test": d[d["Time"] >= t2]}


def bolme_ozeti(ad, k):
    return pd.DataFrame([{"Bölme": ad, "Küme": n, "İşlem": len(p), "Dolandırıcılık": int(p["Class"].sum()),
                          "Oran (%)": round(100 * p["Class"].mean(), 4),
                          "İlk saat": round(p["Time"].min() / 3600, 2),
                          "Son saat": round(p["Time"].max() / 3600, 2)} for n, p in k.items()])


def sizinti_kontrolu(ad, k, toplam):
    """Kümeler arasında ortak kayıt var mı, zaman sırası bozuluyor mu?"""
    e, d, t = k["eğitim"], k["doğrulama"], k["test"]
    birlesik = pd.concat([e, d, t])
    s = [("Satırların tamamı kümelere dağıldı", len(birlesik) == toplam),
         ("Bir satır iki kümede yer almıyor", birlesik.index.is_unique),
         ("Kümeler arasında birebir aynı kayıt yok", not birlesik.duplicated().any())]
    if ad == "Kronolojik":
        s.append(("Eğitim < doğrulama < test zaman sırası",
                  e["Time"].max() < d["Time"].min() and d["Time"].max() < t["Time"].min()))
    return pd.DataFrame([{"Bölme": ad, "Kontrol": a, "Sonuç": "GEÇTİ" if b else "KALDI"} for a, b in s])


def main():
    yol = Path(sys.argv[1] if len(sys.argv) > 1 else "creditcard.csv")
    if not yol.exists():
        sys.exit(f"{yol} bulunamadı. Kaggle'dan indirip bu klasöre koy.")
    CIKTI.mkdir(exist_ok=True)
    ham = pd.read_csv(yol)
    eksik_sutun = {"Time", "Amount", "Class"} - set(ham.columns)
    if eksik_sutun:
        sys.exit(f"Beklenen sütunlar yok: {eksik_sutun}")

    # 1) Tekrar kayıtlar bölmeden ÖNCE silinir; yoksa aynı kayıt eğitime ve teste düşebilir.
    tekrar = ham.duplicated()
    df = ham[~tekrar].reset_index(drop=True)
    genel = pd.DataFrame([{"Veri": n, "İşlem": len(x), "Dolandırıcılık": int(x["Class"].sum()),
                           "Oran (%)": round(100 * x["Class"].mean(), 4) if len(x) else 0}
                          for n, x in (("Ham", ham), ("Silinen tekrarlar", ham[tekrar]), ("Temiz", df))])

    # 2) Amount ve Time özetleri
    tutar = df.groupby("Class")["Amount"].describe(percentiles=[.5, .95, .99]).round(2).reset_index()
    tutar["Class"] = tutar["Class"].map({0: "Normal", 1: "Dolandırıcılık"})
    saat = (df["Time"] // 3600).astype(int)
    saatlik = df.groupby(saat)["Class"].agg(["size", "sum"]).rename_axis("Saat").reset_index()
    saatlik.columns = ["Saat", "İşlem", "Dolandırıcılık"]

    sakin = saat.isin(SAKIN_SAATLER)
    sakin_tablo = pd.DataFrame([{"Saatler": n, "İşlem": int(m.sum()), "Dolandırıcılık": int(df.loc[m, "Class"].sum()),
                                 "Oran (%)": round(100 * df.loc[m, "Class"].mean(), 4)}
                                for n, m in (("Sakin (1-6 ve 25-30)", sakin), ("Diğer", ~sakin))])
    dol = df.loc[df["Class"] == 1, "Amount"]
    grup = pd.cut(dol, [-1, 10, 100, float("inf")], labels=["10 ve altı", "10-100", "100 üstü"])
    tutar_grup = dol.groupby(grup, observed=False).agg(["size", "sum"]).rename_axis("Tutar").reset_index()
    tutar_grup.columns = ["Tutar (avro)", "Dolandırıcılık", "Toplam tutar"]
    tutar_grup["Sayıdaki pay (%)"] = (100 * tutar_grup["Dolandırıcılık"] / len(dol)).round(1)
    tutar_grup["Tutardaki pay (%)"] = (100 * tutar_grup["Toplam tutar"] / dol.sum()).round(1)
    tutar_grup["Toplam tutar"] = tutar_grup["Toplam tutar"].round(2)

    # 3) İki bölme ve sızıntı kontrolleri
    bolmeler = {"Rastgele tabakalı": rastgele_bol(df), "Kronolojik": kronolojik_bol(df)}
    ozet = pd.concat([bolme_ozeti(a, k) for a, k in bolmeler.items()])
    kontrol = pd.concat([sizinti_kontrolu(a, k, len(df)) for a, k in bolmeler.items()])

    # 4) Grafikler
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    ax[0].bar(saatlik["Saat"], saatlik["İşlem"], align="edge", color="#5B8DB8")
    ax[0].set_ylabel("İşlem sayısı")
    ax[1].bar(saatlik["Saat"], saatlik["Dolandırıcılık"], align="edge", color="#C0504D")
    ax[1].set_ylabel("Dolandırıcılık sayısı")
    ax[1].set_xlabel("İlk işlemden sonra geçen saat")
    for a in ax:
        for n in ("doğrulama", "test"):
            a.axvline(bolmeler["Kronolojik"][n]["Time"].min() / 3600, color="black", ls="--", lw=1)
    ax[0].set_title("Saatlere göre işlemler (kesikli çizgiler: kronolojik bölme sınırları)")
    fig.tight_layout()
    fig.savefig(CIKTI / "zaman.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.boxplot([df.loc[df["Class"] == c, "Amount"] + 1 for c in (0, 1)])
    ax.set_xticks([1, 2])
    ax.set_xticklabels(["Normal", "Dolandırıcılık"])
    ax.set_yscale("log")
    ax.set_ylabel("Amount + 1 (logaritmik)")
    ax.set_title("İşlem tutarı")
    fig.tight_layout()
    fig.savefig(CIKTI / "tutar.png", dpi=150)
    plt.close(fig)

    # 5) Rapor: yalnızca hesaplanan sayılar yazılır, yorum içermez.
    for ad, t in (("genel", genel), ("tutar", tutar), ("saatlik", saatlik),
                  ("sakin_saatler", sakin_tablo), ("tutar_grup", tutar_grup), ("bolme", ozet), ("sizinti", kontrol)):
        t.to_csv(CIKTI / f"{ad}.csv", index=False, encoding="utf-8-sig")
    rapor = ["# Veri keşif raporu", f"Dosya: {yol.name} | Tohum: {TOHUM}",
             "## 1. Sınıf dağılımı ve tekrar kayıtlar", tablo(genel),
             f"Eksik değer sayısı: {int(ham.isna().sum().sum())}",
             "## 2. Amount", tablo(tutar), "![Tutar](tutar.png)",
             "Dolandırıcılıkların tutara göre dağılımı:", tablo(tutar_grup),
             f"Tutarı 0 olan dolandırıcılık sayısı: {int((dol == 0).sum())}",
             "## 3. Time", f"Kapsanan süre: {df['Time'].max() / 3600:.1f} saat", "![Zaman](zaman.png)", tablo(sakin_tablo),
             "## 4. Bölmeler", tablo(ozet), "## 5. Sızıntı kontrolleri", tablo(kontrol)]
    (CIKTI / "veri_kesif_raporu.md").write_text("\n\n".join(rapor) + "\n", encoding="utf-8")
    print(genel.to_string(index=False), "\n\n", ozet.to_string(index=False), "\n\n",
          sakin_tablo.to_string(index=False), "\n\n", tutar_grup.to_string(index=False), "\n\n", kontrol.to_string(index=False))
    if (kontrol["Sonuç"] == "KALDI").any():
        sys.exit("\nSızıntı kontrolü kaldı; rapora bak.")
    print("\nRapor hazır: cikti/veri_kesif_raporu.md")


if __name__ == "__main__":
    main()
