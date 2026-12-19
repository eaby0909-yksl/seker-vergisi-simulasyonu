# Türkiye şekerli içecek vergisi simülasyonu

Türkiye'de şekerli içeceklere vergi getirilmesinin obezite, hastalık yükü, sağlık harcaması ve gelir gruplarına dağılım üzerindeki etkisini tahmin eden senaryo (what-if) simülasyonu. Türkiye'de böyle bir vergi uygulanmadığı için gözlenmiş bir hedef değişken yoktur; model eğitilmez. Parametreler literatür ve resmi istatistiklerden alınır, belirsizlik Monte Carlo ile (2.000 tur) taşınır ve sonuçlar ortalama ile %95 aralık (2,5.–97,5. yüzdelik) olarak verilir.

## Hesap zinciri

vergi → fiyat (yansıma oranı 0,822) → tüketim (esneklik −1,59) → enerji → vücut ağırlığı (Hall: 22 kcal/gün ≈ 1 kg) → BKİ dağılımı → hastalık insidansı (PIF) → T2D, iskemik kalp hastalığı ve inme için paralel yaşam tabloları → HALY, sağlık harcaması, vergi geliri → gelir dilimine dağılım.

Birim: 17 yaş grubu × 2 cinsiyet × 5 gelir dilimi (170 hücre), yıllık adımlar, 2025 başlangıç nüfusu (15+ yaş, 68.561.445 kişi), yaşam boyu ufku 86 yıl.

| Senaryo | Tanım |
|---|---|
| S0 | Mevcut ÖTV/KDV yapısı |
| S1, S2 | %10 ve %20 ek ad valorem vergi |
| S3 | Şeker içeriğine göre kademeli vergi (≥8 g/100 ml: 5,67 TL/L; 5–8 g: yarısı; 2025 fiyatı) |
| S4 | S3 + üreticilerin şekeri %20–45 azaltması (varsayım) |
| S5 | S2 + gelirin en düşük gelir dilimine aktarılması |

## Depo yapısı

```
src/
  seker_vergisi_model.ipynb   model, duyarlılık analizleri, doğrulama, ek ML emülatörü
  export_figures.py           defterdeki şekilleri report/figures/ altına çıkarır
  charts.py                   rapor şekilleri (data/results/ CSV'lerinden)
  build_report.py             report/Seker_Vergisi_Rapor.html
  table_s9.py                 yeni duyarlılık analizlerinin sayısal CSV'si
  run_all.py                  hepsini sırayla çalıştırır
data/
  raw/                        girdiler: parametre tablosu (xlsx), TBSA 2017 PDF, TÜİK COICOP TÜFE dosyaları
  results/                    modelin ürettiği tablolar (CSV)
report/                       HTML rapor ve şekiller
```

## Çalıştırma

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python src/run_all.py              # tam çalışma (≈ 5–6 dk)
N_MC=200 python src/run_all.py     # hızlı deneme
```

Defter depo kökünden ya da `src/` içinden çalıştırılabilir; yolları `data/raw` ve `data/results` olarak kendisi bulur. Rastgele tohum sabittir (`SEED`), aynı girdiyle sonuçlar yeniden üretilir.

## Ana sonuçlar (2.000 tur, iskontolu, S0'a göre fark)

| Senaryo | Önlenen obez kişi (10. yıl) | Önlenen T2D (yaşam boyu) | HALY (yaşam boyu) | Net sağlık tasarrufu (milyar TL) | Vergi geliri (milyar TL; transfer) |
|---|---|---|---|---|---|
| S1 %10 | 103.706 [61.876; 152.229] | 32.039 [18.856; 47.951] | 50.731 [29.132; 76.568] | 10,3 [4,7; 17,8] | 128 [121; 135] |
| S2 %20 | 206.869 [123.565; 303.336] | 64.055 [37.707; 95.844] | 101.422 [58.246; 152.974] | 21,0 [9,7; 36,2] | 218 [188; 246] |
| S3 kademeli | 83.982 [50.098; 123.301] | 25.934 [15.263; 38.818] | 41.063 [23.566; 61.956] | 8,8 [4,3; 15,0] | 55 [52; 57] |
| S4 kademeli + reformülasyon | 279.970 [203.915; 356.603] | 86.843 [61.450; 113.255] | 137.614 [93.797; 186.718] | 31,1 [18,1; 47,8] | 32 [21; 48] |

Vergi geliri sağlık kazancı değil, vergi ödeyenden devlete aktarımdır; sağlık tasarrufuyla toplanmaz. Net sağlık tasarrufu = sağlık harcaması tasarrufu − idari maliyet (vergi gelirinin %1'i varsayımı). Tüm tablolar `data/results/` altındadır.

### Duyarlılık analizleri

| Analiz | Dosya |
|---|---|
| Tek yönlü analizler (iskonto, vergiye tabi pay, göreli risk, ikame, maliyet, başlangıç obezite, esneklik, yansıma, gecikme) | `duyarlilik_analizleri.csv` |
| Muhafazakâr esneklik (−0,67), tüm senaryolar | `muhafazakar_esneklik_sonuclari.csv` |
| Vergiye tabi tüketim 1,5× ve 2× | `yuksek_tuketim_duyarliligi.csv` |
| S4'te sabit %5/%10/%15 şeker azaltımı; S2 ile aynı ortalama fiyat artışını veren kademeli vergi | `s4_reformulasyon_esit_fiyat.csv` |
| Gelir dilimine göre tüketim varsayımı (ana + iki sınır senaryo) | `esitlik_tuketim_varsayimi.csv` |
| Yukarıdaki üç yeni analizin sayısal biçimi (ortalama, alt, üst) | `tablo_S9_yeni_duyarlilik_analizleri.csv` |

Öne çıkan bulgular:

- Etki vergiye tabi tüketimle doğrusal ölçeklenir: S2 için yaşam boyu HALY 101 bin (ana), 152 bin (1,5×), 203 bin (2×).
- S4, S2'yi ancak şeker azaltımı yaklaşık %20 ve üzerindeyse geçer (HALY: %5 → 57 bin, %10 → 69 bin, %15 → 86 bin).
- Kademe tutarı S2 ile aynı ortalama fiyat artışını (%16,5) verecek şekilde ölçeklenirse (≈ 16,3 TL/L) S3 aynı hacim azalmasında daha çok HALY verir (118 bin) ama vergi geliri yaklaşık yarıdır (115 milyar TL).
- Muhafazakâr esneklikte (−0,67) S2'nin yaşam boyu HALY'si 43 bindir.

## Önemli varsayımlar ve sınırlar

- **Fiyat yılı:** Parasal değerler 2025 TL'dir. Raf fiyatları Aralık 2026'ya (07.12.2026) aittir ve TÜFE artışıyla (≈ %30, `PRICE_DEFLATOR = 1,30`) 2025 fiyatına indirilir. Bu oran bir varsayımdır; kesin TÜFE oranıyla güncellenmelidir.
- **Tüketim vekili:** TBSA 2017'de şekerli içecek ayrı bir değişken değildir; "diğer alkolsüz içecek" vekilinden taze meyve suyu ve %100 meyve suyu payı düşülerek hesaplanır. Olasılıksal analizde örneklenmez; belirsizliği yalnızca duyarlılık analizlerinde (tüketim −%20, 1,5×, 2×) taşınır.
- **Gelir dilimine göre tüketim:** HBA 2025 kalite raporunda alkolsüz içeceğin gelir grubuna göre ayrıntısı yoktur (13 ana grup). Ana analiz, şekerli içeceğin gıda harcamasındaki payını tüm dilimlerde sabit alır; iki sınır senaryo ayrıca raporlanır. Bölüm, ECEA'nın yalnızca iki bileşenini (vergi yükü, sağlık kazancı) kapsayan bir dağılımsal etki analizidir; finansal risk koruması modellenmemiştir.
- **S4 şeker azaltımı** (%20–45) kaynağa dayanmaz, varsayımdır.
- **Ürünler eşit tüketilir:** Vergiye tabi 14 ürünün satış payı verisi yoktur.
- **Türkiye'ye özgü yansıma oranı** TÜİK TÜFE verisiyle (2016–2021, fark-içinde-fark) tahmin edilmiş, ancak yöntemler arasında çok değiştiği için ana analizde kullanılmamıştır (defter bölüm 14).
- **Başlangıç obezite:** Ana analiz TBSA 2017 ölçülmüş dağılımını 2025 nüfusuna uygular; TÜİK 2025 beyana dayalı oran (%21,8) duyarlılık analizindedir. Beyana kalibre edildiğinde HALY'nin artması mekaniktir: GBD insidansı sabit kaldığı için PIF'in paydası küçülür.
- Hastalıklar arası etkileşim, iyileşme (remisyon), üç hastalık dışındaki sağlık harcamaları ve GBD belirsizliği modellenmemiştir.
- OP74 (2016) karşılaştırması bir büyüklük kontrolüdür; özetin girdileri doğrulanamamıştır.

## Veri kaynakları

TBSA 2017 (içecek sıklığı, boy-kilo), TÜİK Nüfus 2025, TÜİK HBA 2025 kalite raporu, TÜİK TÜFE (COICOP 2018), GBD 2023 Türkiye hızları, Guh ve ark. 2009 (göreli riskler), GBD 2021 engellilik ağırlıkları, Andreyeva 2022, Teng 2019, Cabrera Escobar 2013 (esneklik), Hall 2011 (enerji–kilo), Market etiket/fiyat verisi (Migros, 07.12.2026). Parametrelerin değer, aralık, dağılım ve kaynakları `data/raw/Seker_Vergisi_Parametre_Tablosu.xlsx` içindedir.
