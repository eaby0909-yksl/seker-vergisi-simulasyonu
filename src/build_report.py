import base64, html
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "results"
FIG = ROOT / "report" / "figures"
OUT = ROOT / "report" / "Seker_Vergisi_Rapor.html"

NB_FIGURES = {1: "nb_obezite_zaman", 2: "nb_esitlik_yuk_haly", 3: "nb_tornado_maliyet_etkililik"}

def img(n, alt, cap):
    b = base64.b64encode((FIG / f"{NB_FIGURES[n]}.png").read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}" alt="{html.escape(alt)}"><figcaption>{cap}</figcaption></figure>'

import re
_num = re.compile(r"^[\d\.,\s\[\];\-−–%]+$")
def tr_num(v):
    """İngilizce sayı biçimini (1,234.5) Türkçe'ye (1.234,5) çevirir; yalnızca sayısal hücrelerde."""
    v = str(v)
    return v.translate({ord(","): ".", ord("."): ","}) if _num.match(v) and re.search(r"\d", v) else v

def cimg(name, alt, cap):
    b = base64.b64encode((FIG / f"{name}.png").read_bytes()).decode()
    return f'<figure><img src="data:image/png;base64,{b}" alt="{html.escape(alt)}"><figcaption>{cap}</figcaption></figure>'

def table(df, cls="", note=""):
    h = ["<table class='%s'><thead><tr>" % cls] + [f"<th>{html.escape(str(c))}</th>" for c in df.columns] + ["</tr></thead><tbody>"]
    for _, r in df.iterrows():
        h.append("<tr>" + "".join(f"<td>{html.escape(tr_num(v))}</td>" for v in r.values) + "</tr>")
    h.append("</tbody></table>")
    if note: h.append(f"<p class='note'>{note}</p>")
    return "".join(h)

def mean_of(s): return tr_num(str(s).split(" [")[0])
def f(x, n=2): return f"{x:.{n}f}".replace(".", ",")

pay = pd.read_csv(D / "vergiye_tabi_pay_yas_cinsiyet.csv")
pay["vergiye_tabi_pay"] = (pay.vergiye_tabi_pay * 100).round(0).astype(int).astype(str) + "%"
pay_t = pay.pivot(index="yas", columns="cinsiyet", values="vergiye_tabi_pay").reindex(["15-18", "19-64", "65+"]).reset_index()
pay_t.columns = ["Yaş grubu", "Erkek", "Kadın"]

main = pd.read_csv(D / "ana_sonuc_tablosu.csv")
cols = {"Senaryo": "Senaryo", "Önlenen obez kişi (ufuk sonunda)": "Önlenen obez kişi (ufuk sonunda)", "Önlenen T2D vakası": "Önlenen diyabet (T2D)",
        "Önlenen İKH vakası": "Önlenen kalp hastalığı (İKH)", "Önlenen inme vakası": "Önlenen inme", "Kazanılan HALY (iskontolu)": "Kazanılan HALY",
        "Net maliyet tasarrufu (milyar TL, iskontolu)": "Net sağlık harcaması tasarrufu (milyar TL)",
        "Vergi geliri (milyar TL, iskontolu; transfer)": "Vergi geliri (milyar TL) – sağlık kazancı değil, transfer"}
main_blocks = ""
for u in ["10 yıl", "20 yıl", "Yaşam boyu"]:
    sub = main[main.Ufuk == u][list(cols)].rename(columns=cols)
    main_blocks += f"<h4>{u}</h4>" + table(sub, "wide")

eq = pd.read_csv(D / "esitlik_tablosu.csv"); eq.columns = ["Senaryo", "Dilim", "yuk", "haly"]
def eqs(sc, col): return eq[eq.Senaryo == sc].set_index("Dilim")[col]
eq_t = pd.DataFrame({
    "Gelir dilimi": ["1 (en düşük)", "2", "3", "4", "5 (en yüksek)"],
    "S2 %20 – yük (% harcama)": eqs("S2", "yuk").values, "S2 – HALY / 100 bin": eqs("S2", "haly").values,
    "S3 kademeli – yük": eqs("S3", "yuk").values, "S3 – HALY / 100 bin": eqs("S3", "haly").values,
    "S5 gelir aktarımlı – yük": eqs("S5", "yuk").values})
br = pd.read_csv(D / "esitlik_brezilya_esneklik.csv")
br.columns = ["Gelir dilimi", "Aynı esneklik – yük (% harcama)", "Aynı esneklik – HALY / 100 bin", "Gelire göre esneklik – yük", "Gelire göre esneklik – HALY / 100 bin"]

alt = pd.read_csv(D / "duyarlilik_analizleri.csv")
alt = alt[["Grup", "Varsayım", "Önlenen obez kişi (10. yıl)", "HALY (yaşam boyu)", "Net maliyet tasarrufu (milyar TL)"]]

dec = pd.read_csv(D / "karar_ozeti.csv")
dec_t = dec[["Senaryo", "Önlenen obez kişi, 10. yıl", "Obez sayısında azalış, 10. yıl (%)", "Önlenen T2D, yaşam boyu", "HALY kazancı, yaşam boyu (toplam)",
             "HALY kazancı / 100 bin kişi", "Net sağlık harcaması tasarrufu (milyar TL)", "Vergi geliri (milyar TL; transfer)"]]

op = pd.read_csv(D / "op74_karsilastirma.csv")
op = op[["Senaryo", "Cinsiyet", "Model (başlangıçta 35+)", "OP74 2031", "Oran (model/OP74)"]]

cons = pd.read_csv(D / "muhafazakar_esneklik_sonuclari.csv")
cons.columns = ["Senaryo", "Önlenen obez kişi (10. yıl)", "Önlenen diyabet (yaşam boyu)", "HALY (yaşam boyu)", "Net sağlık harcaması tasarrufu (milyar TL)", "Vergi geliri (milyar TL; transfer)"]
pt = pd.read_csv(D / "yansima_analizi.csv")
hi_c = pd.read_csv(D / "yuksek_tuketim_duyarliligi.csv")[["Tüketim çarpanı", "Senaryo", "Önlenen obez kişi (10. yıl)", "Önlenen T2D (yaşam boyu)", "HALY (yaşam boyu)", "Net maliyet tasarrufu (milyar TL)", "Vergi geliri (milyar TL; transfer)"]]
s4a = pd.read_csv(D / "s4_reformulasyon_esit_fiyat.csv")[["Senaryo", "Ort. fiyat artışı (%)", "Hacim değişimi (%)", "Enerji (kcal/L)", "Önlenen T2D (yaşam boyu)", "HALY (yaşam boyu)", "Net maliyet tasarrufu (milyar TL)", "Vergi geliri (milyar TL; transfer)"]]
eqa = pd.read_csv(D / "esitlik_tuketim_varsayimi.csv")
eqa_t = eqa.pivot(index="Dilim", columns="Varsayım", values="Vergi yükü (% tüketim)").add_suffix(" – yük").join(
    eqa.pivot(index="Dilim", columns="Varsayım", values="HALY kazancı / 100 bin (yaşam boyu)").add_suffix(" – HALY / 100 bin"))
eqa_t = eqa_t[[c for lab in ["Ana: şekerli içecek gıda harcamasıyla orantılı", "Sınır 1: toplam tüketimle orantılı", "Sınır 2: kişi başı eşit tüketim"] for c in (lab + " – yük", lab + " – HALY / 100 bin")]].reset_index()
pt_t = pt.rename(columns={"Spesifikasyon": "Yöntem", "Kola payı": "Kola payı varsayımı", "β (yansıma)": "Yansıma oranı", "alt (%95)": "Alt (%95)", "üst (%95)": "Üst (%95)", "Ay sayısı": "Ay sayısı"})
chk = pd.read_csv(D / "dogrulama_kontrolleri.csv")
rel_t = chk.iloc[-2:].copy(); rel_t.columns = ["Kontrol", "Model", "OP74 referansı", "Tuttu mu?"]; rel_t["Tuttu mu?"] = rel_t["Tuttu mu?"].map({True: "Evet", False: "Hayır"})
ms = pd.read_csv(D / "ml_model_basari.csv", index_col=0)
cmp = pd.read_csv(D / "ml_vs_simulator.csv")
med_adv = cmp[cmp.senaryo.isin(["S1", "S2", "S5"])].fark_yuzde.abs().median()

S2 = dec[dec.Senaryo == "S2"].iloc[0]
IMG1 = img(1, "Obezite oranı zaman çizgisi", "Şekil 1. Sol: 2025'te 15 yaş ve üzeri olanlardan oluşan sabit bir grubun (kapalı kohort) obezite oranı. Çizgiler neredeyse üst üste, çünkü fark küçük; yükseliş vergiden değil, grubun yaşlanmasından (yaş ilerledikçe obezite artıyor). Sağ: vergili senaryoların vergisiz senaryodan (S0) farkı, yüzde puan olarak. Gölge alan %95 belirsizlik aralığı.")
IMG2 = img(2, "Gelir dilimine göre vergi yükü ve sağlık kazancı", "Şekil 2. Sol: ödenen ek verginin dilimin toplam harcamasındaki payı. Eksi değer, S5'te vergiden toplanan paranın en düşük gelirli gruba geri verilmesi sonucu net kazanç demektir. Sağ: yaşam boyu sağlıklı yaşam yılı kazancı (100.000 kişi başına). S2 ve S5 sağlık açısından aynı olduğu için üst üste biniyor.")
IMG3 = img(3, "Duyarlılık ve maliyet-etkililik", "Şekil 3. Sol: sonucu en çok etkileyen belirsiz değerler (çubuk uzunluğu etkinin gücü, işaret yönü). Sağ: her nokta modelin bir denemesi; hepsi sağ üst bölgede, yani her denemede hem sağlık kazancı hem net sağlık harcaması tasarrufu var.")

C_PAY = cimg("e_pay", "Vergiye tabi pay", "Şekil A. Şekerli içecek tüketiminin vergiye tabi payı yaş ve cinsiyete göre. Gençlerde kola, hazır meyve suyu ve soğuk çay ağırlıkta olduğu için pay yüksek; yaşlılarda taze sıkılmış meyve suyu payı büyük.")
C_KUTU = cimg("e_kutu", "Günde 1 kutu için kilo farkı", "Şekil B. Elle hesap örneği: günde 1 kutu şekerli içecek içen yetişkinde vergiyle uzun vadeli kilo farkı.")
C_CHAIN = cimg("e_chain", "Senaryo etkileri", "Şekil C. Sol: her senaryoda vergiye tabi içeceğin hacmi ne kadar azalıyor. Sağ: içilen her litre başına enerji farkı. S4'te hacim az değişirken enerji çok düşer, çünkü üreticiler içeceğin şekerini azaltır (hacimden değil içerikten tasarruf).")
C_MAIN = cimg("e_main", "Ana sağlık sonuçları", "Şekil D. Senaryolara göre 10. yılda daha az obez kişi, yaşam boyu önlenen diyabet vakası ve kazanılan sağlıklı yaşam yılı (HALY). Siyah çizgi %95 belirsizlik aralığı. (bin = 1.000)")
C_CASES = cimg("e_cases", "Hastalık türüne göre önlenen vakalar", "Şekil E. Yaşam boyu önlenen hastalık vakaları, hastalık türüne göre. En büyük kalem diyabet; kalp hastalığı ve inme daha az.")
C_HOR = cimg("e_horizon", "Zaman ufkuna göre sonuçlar", "Şekil F. Sağlık kazancı ve net sağlık harcaması tasarrufu zaman ufkuna göre. Kazanç yıllar içinde birikir; 10 yılda net tasarruf küçüktür ve %95 aralığı sıfırın altına inebilir (verginin toplanma maliyeti baştan gelir, hastalık önlemenin parası sonra birikir).")
C_MONEY = cimg("e_money", "Sağlık tasarrufu ve vergi geliri", "Şekil G. Yaşam boyu net sağlık harcaması tasarrufu, idari maliyet ve vergi geliri. Vergi geliri (taralı) bir sağlık kazancı değil, vergi ödeyenden devlete aktarımdır; sağlık tasarrufuyla toplanmaz.")
C_EQ = cimg("e_equity", "Gelir dilimlerine göre dağılım", "Şekil H. Sol: vergi yükü düşük gelirli dilimde daha yüksek (geriye dönük). Orta: ana analizde sağlık kazancı üst dilimde daha yüksek (tüketim harcama payıyla orantılı alındığı için). Sağ: gelire göre farklı esneklik (Brezilya) varsayıldığında fark daralır.")
C_SENS = cimg("e_sens", "Duyarlılık analizleri", "Şekil I. %20 vergide yaşam boyu HALY'nin tek tek varsayımlara göre değişimi. Kesikli çizgi ana analiz; yatay çizgi %95 aralık.")
C_OP = cimg("e_base_op74", "Başlangıç obezite ve OP74 karşılaştırması", "Şekil J. Sol: başlangıç obezite için kullanılan değerler. Ölçülmüş TBSA, beyana dayalı TÜİK'ten yüksek. Sağ: modelin 20 yıl sonra (başlangıçta 35+ kohort) önlediği obez kişi sayısı ile OP74'ün (2016) 2011–2031 tahmini; erkeklerde model 1,1 kat, kadınlarda 0,7–0,8 kat.")

C_PT = cimg("e_passthrough", "Türkiye'ye özgü yansıma oranı", "Şekil P. Sol (şekil metinleri İngilizcedir): işlenmiş (vergili) gruplar ile su ve paketli gıda arasındaki göreli log fiyat farkı (TÜİK COICOP 2018, 2016–2021); kesikli çizgi 2018 ÖTV'si (kola dışı içecekler ve meyve suları %10), noktalı çizgi 2020 kola ÖTV artışı (%25→%35). Sağ: farklı yöntemlerle tahmin edilen yansıma oranı ve %95 aralığı. Tahminler yöntemlere göre −0,2 ile 1,9 arasında değişiyor; literatür değeri 0,822. Güvenilir olmadığı için modelde kullanılmadı.")
C_CONS = cimg("e_cons", "Muhafazakâr esneklik", "Şekil C. Ana esneklik (−1,59) ile muhafazakâr esneklik (−0,67) altında yaşam boyu HALY ve net sağlık harcaması tasarrufu. Türkiye'de fiyat tepkisi daha zayıfsa etki yarıdan azına düşer.")
CSS = """
:root{--c:#0f6b5e;--bg:#f6f8f7;--card:#fff;--tx:#1f2933;--mut:#52606d;--warn:#b45309;--warnbg:#fff7ed;--okbg:#ecfdf5;--bd:#d9e2ec}
*{box-sizing:border-box}body{font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--tx);background:var(--bg);margin:0;line-height:1.65}
header{background:var(--c);color:#fff;padding:42px 20px}header .in,main{max-width:1000px;margin:0 auto}
header h1{margin:0 0 8px;font-size:30px}header p{margin:0;opacity:.92}
main{padding:26px 20px 70px}nav{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px 22px;margin:0 0 26px}
nav ol{margin:6px 0 0;padding-left:20px;columns:2}nav a{color:var(--c);text-decoration:none}
section{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:24px 28px;margin:0 0 22px}
h2{margin-top:0;color:var(--c);border-bottom:2px solid var(--bg);padding-bottom:8px}h3{color:#134e4a;margin-bottom:6px}h4{margin:18px 0 6px}
.box{border-radius:10px;padding:14px 18px;margin:14px 0}.sum{background:var(--okbg);border:1px solid #a7f3d0}.warn{background:var(--warnbg);border:1px solid #fed7aa}
.warn b.t,.sum b.t{display:block;margin-bottom:4px}.warn b.t{color:var(--warn)}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}
.step{background:var(--bg);border:1px solid var(--bd);border-radius:10px;padding:10px;text-align:center;font-size:14px}.step b{display:block;color:var(--c)}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:14px}th,td{border:1px solid var(--bd);padding:7px 9px;text-align:left;vertical-align:top}
th{background:#e6f2ef}table.wide{font-size:12.5px}.note{font-size:13px;color:var(--mut);margin-top:-4px}
figure{margin:16px 0}figure img{max-width:100%;border:1px solid var(--bd);border-radius:8px}figcaption{font-size:13px;color:var(--mut);margin-top:4px}
.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:12px 0}.kv div{background:var(--bg);border-radius:10px;padding:12px;border:1px solid var(--bd)}
.kv strong{display:block;font-size:22px;color:var(--c)}.kv span{font-size:13px;color:var(--mut)}
code{background:#eef2f6;padding:1px 5px;border-radius:4px;font-size:13px}.ex{background:#f0f9ff;border-left:4px solid #38bdf8;padding:10px 14px;margin:12px 0;border-radius:6px}
dl dt{font-weight:600;margin-top:10px}dl dd{margin:2px 0 0 0;color:var(--mut)}
@media print{body{background:#fff}section{break-inside:avoid;border:none}header{padding:20px}}
"""

HTML = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Şekerli İçecek Vergisi: Sağlık, Ekonomi ve Eşitlik Üzerine Etkiler – Rapor</title><style>{CSS}</style></head><body>
<header><div class="in"><h1>Şekerli İçecek Vergisi Türkiye'de Ne Değiştirir?</h1>
<p>Obezite, hastalık, sağlık harcaması ve gelir grupları üzerine bir model çalışması – adım adım anlatım (diyetisyen / sağlık profesyonelleri için)</p>
<p style="margin-top:8px;font-size:14px">Tarih: 12 Aralık 2026 (revize) · Veriler: TBSA 2017, TÜİK 2025, GBD 2023 ve literatür</p></div></header>
<main>
<nav><b>İçindekiler</b><ol>
<li><a href="#ozet">Kısaca ne bulduk?</a></li><li><a href="#soru">Soru ve senaryolar</a></li><li><a href="#veri">Hangi verileri kullandık?</a></li>
<li><a href="#yontem">Adım adım yöntem</a></li><li><a href="#bulgu">Bulgular</a></li><li><a href="#duyarlilik">Sonuç hangi varsayıma bağlı?</a></li>
<li><a href="#dogrulama">Kontroller ve doğrulama</a></li><li><a href="#yorum">Vergi mantıklı mı?</a></li><li><a href="#sinir">Sınırlılıklar</a></li>
<li><a href="#ek">Ek: makine öğrenmesi</a></li><li><a href="#ekyansima">Ek: Türkiye yansıma analizi</a></li><li><a href="#sozluk">Sözlük</a></li></ol></nav>

<section id="ozet"><h2>1. Kısaca ne bulduk?</h2>
<div class="box sum"><b class="t">Özet</b><ol>
<li><b>Yön olumlu:</b> Şekerli içeceklere vergi koymak, obeziteyi ve diyabeti azaltıyor; yaşam boyu ufkunda modelin 2.000 denemesinin hepsinde sağlık kazancı ve net sağlık harcaması tasarrufu pozitif çıkıyor (ilk 10 yılda net tasarruf negatif olabilir).</li>
<li><b>Etki mütevazı:</b> %20'lik ek vergide 10. yılda yaklaşık <b>{mean_of(S2["Önlenen obez kişi, 10. yıl"])}</b> kişi daha az obez (obez sayısında yaklaşık %{mean_of(S2["Obez sayısında azalış, 10. yıl (%)"])} azalma). Türkiye'de vergiye tabi şekerli içecekten gelen enerji kişi başına ortalama az (günde yaklaşık 40 ml).</li>
<li><b>Yaşam boyu sağlık kazancı:</b> %20 vergide yaklaşık <b>{mean_of(S2["Önlenen T2D, yaşam boyu"])}</b> diyabet vakası önlenir ve <b>{mean_of(S2["HALY kazancı, yaşam boyu (toplam)"])}</b> sağlıklı yaşam yılı kazanılır (100.000 kişi başına yaklaşık {mean_of(S2["HALY kazancı / 100 bin kişi"])}).</li>
<li><b>Para:</b> Sağlık harcamasından net tasarruf yaklaşık <b>{mean_of(S2["Net sağlık harcaması tasarrufu (milyar TL)"])} milyar TL</b> (yaşam boyu, idari maliyet düşüldükten sonra). Vergi geliri ise yaklaşık <b>{mean_of(S2["Vergi geliri (milyar TL; transfer)"])} milyar TL</b>, ancak bu bir sağlık kazancı değil, vergi ödeyenden devlete para aktarımıdır.</li>
<li><b>Gelir grupları:</b> Vergi, düşük gelirli haneleri harcamalarına oranla daha çok yükler (en düşük dilimde %0,12, en yüksekte %0,05). Toplanan verginin en düşük gelirli gruba geri verilmesi (S5) bu grup için yükü kazanca çevirir, ancak diğer gruplar vergi ödemeye devam eder.</li>
<li><b>Türkiye'de tepki daha zayıf olabilir:</b> Ana analiz meta-analiz esnekliğini (−1,59) kullanıyor. Muhafazakâr esneklikte (−0,67) %20 vergide yaşam boyu HALY yaklaşık 43 bin'e (ana: 101 bin) düşüyor; net sağlık tasarrufu 7,2 milyar TL ve %95 aralığının alt sınırı sıfıra çok yakın [0,3; 15,8].</li>
<li><b>İkame etkiyi belirgin azaltabilir:</b> Azalan şekerli içecek hacminin %25'i ayranla yer değiştirirse HALY yaklaşık %23, %50'si yer değiştirirse yaklaşık %45 azalıyor (ayran 32 kcal/100 ml; literatürde çapraz esneklik olmadığı için varsayıma dayalı senaryo).</li>
<li><b>Dikkat:</b> Sonuçlar bir tahmindir; Türkiye'de böyle bir vergi uygulanmadığı için gerçek sonuç gözlenemez. Model literatür sayılarına dayanır ve bazı varsayımları vardır (Bölüm 9).</li></ol></div>
<div class="kv"><div><strong>≈ 207 bin</strong><span>%20 vergide 10. yılda daha az obez kişi</span></div>
<div><strong>≈ 64 bin</strong><span>%20 vergide yaşam boyu önlenen diyabet</span></div>
<div><strong>≈ 0,17 kg</strong><span>%20 vergide nüfus ortalaması kilo farkı (uzun vadede)</span></div>
<div><strong>≈ 1,4 kg</strong><span>Günde 1 kutu içen kişide %20 vergiyle kilo farkı</span></div></div></section>

<section id="soru"><h2>2. Soru ve senaryolar</h2>
<p><b>Soru:</b> Türkiye'de şekerli içeceklere ek vergi getirilirse 10 yıl, 20 yıl ve yaşam boyu içinde obezite, hastalık ve sağlık harcaması nasıl değişir ve bu etkiler gelir gruplarına nasıl dağılır?</p>
<p><b>Neden bir "model"?</b> Vergi henüz getirilmedi; "vergi sonrası obezite oranı" diye ölçülmüş bir veri yok. Bu yüzden "ya vergi olsaydı?" sorusunu, araştırmalardan alınan sayıları birbirine bağlayan bir hesap zinciriyle (simülasyon) cevaplıyoruz. Bu tür çalışmalara <i>senaryo analizi</i> denir. Buradaki sonuçların hepsi bu hesap zincirinden gelir.</p>
<p>Bugün Türkiye'de kolalı içeceklerde ÖTV %35, diğer şekerli içeceklerde %10, ayrıca KDV %10 uygulanıyor. %100 meyve suyu ve sütlü içecekler vergi dışı. Karşılaştırdığımız altı senaryo:</p>
<table><thead><tr><th>Kod</th><th>Senaryo</th><th>Açıklama</th></tr></thead><tbody>
<tr><td>S0</td><td>Mevcut durum</td><td>Hiçbir şey değişmiyor (karşılaştırma noktası)</td></tr>
<tr><td>S1</td><td>%10 ek vergi</td><td>Şekerli içeceğin fiyatı üzerinden</td></tr>
<tr><td>S2</td><td>%20 ek vergi</td><td>Dünya Sağlık Örgütü'nün önerdiği en az %20 fiyat artışına denk gelen düzey</td></tr>
<tr><td>S3</td><td>Şekere göre kademeli vergi</td><td>100 ml'de 5 g'dan az şeker: vergisiz · 5–8 g: alt kademe · 8 g ve üzeri: üst kademe (litre başına 5,67 TL, alt kademe yarısı). Süt bazlı içecekler ve %100 meyve suyu hariç. İngiltere'deki uygulamaya benzer.</td></tr>
<tr><td>S4</td><td>S3 + üreticiler şekeri azaltır</td><td>Firmaların vergiden kaçınmak için tarifi hafifletmesi (şekerde %20–45 azalma varsayıldı)</td></tr>
<tr><td>S5</td><td>S2 + gelirin geri verilmesi</td><td>%20 vergi ve toplanan verginin en düşük gelirli gruba aktarılması</td></tr></tbody></table>
<p>Sonuçlar her zaman "vergi yoksa (S0) durum ne olurdu" ile karşılaştırılarak, yani <b>fark</b> olarak verilir. Üç zaman ufku: 10 yıl, 20 yıl ve yaşam boyu (2025'ten sonraki 86 yıl).</p></section>

<section id="veri"><h2>3. Hangi verileri kullandık?</h2>
<table><thead><tr><th>Veri</th><th>Kaynak</th><th>Ne için?</th></tr></thead><tbody>
<tr><td>Besin tüketim sıklığı ve 24 saatlik geri çağırma</td><td>Türkiye Beslenme ve Sağlık Araştırması (TBSA) 2017</td><td>Kimin ne kadar şekerli içecek içtiği; hazır meyve suyu, taze sıkılmış meyve/sebze suyu, kolalı içecek, soğuk çay, enerji içeceği sıklıkları (yaş ve cinsiyete göre)</td></tr>
<tr><td>Boy, kilo ve beden kütle indeksi (BKİ) dağılımı</td><td>TBSA 2017 (ölçülmüş); 15–18 yaş için WHO BKİ-yaş referansı</td><td>Başlangıçta kaç kişi zayıf, normal, fazla kilolu, obez; ortalama boylar; ergenlerde BKİ eşikleri</td></tr>
<tr><td>Obezite oranı %21,8 (2025)</td><td>TÜİK Türkiye Sağlık Araştırması 2025 (beyana dayalı)</td><td>Duyarlılık analizinde başlangıç obezite alternatifi</td></tr>
<tr><td>Nüfus</td><td>TÜİK 2025</td><td>15 yaş ve üzeri 68.561.445 kişi</td></tr>
<tr><td>Hastalık sıklığı ve ölüm hızları</td><td>Küresel Hastalık Yükü (GBD) 2023</td><td>Tip 2 diyabet, iskemik kalp hastalığı, iskemik inme: yeni vaka, mevcut vaka ve ölüm (yaş × cinsiyet)</td></tr>
<tr><td>BKİ'ye göre hastalık riski</td><td>Guh ve ark. 2009</td><td>Fazla kilolu veya obez olmanın hastalık riskini kaç kat artırdığı</td></tr>
<tr><td>Fiyat tepkisi (esneklik) ve vergi yansıması</td><td>Andreyeva 2022, Cabrera Escobar 2013, Teng 2019 (meta-analizler)</td><td>Fiyat %1 artınca tüketimin ne kadar düştüğü; verginin ne kadarının fiyata yansıdığı</td></tr>
<tr><td>Aylık TÜFE (COICOP 2018, 5'li düzey: meşrubat, meyve suyu, su, gıda)</td><td>TÜİK, 2016–2021</td><td>Türkiye'ye özgü verginin fiyata yansıma oranının hesaplanması</td></tr>
<tr><td>Kilo-enerji ilişkisi</td><td>Hall ve ark. 2011</td><td>Günlük enerji farkının kiloya dönüşümü</td></tr>
<tr><td>Ürün etiketi ve fiyatı (23 ürün)</td><td>Market kayıtları, üretici etiketleri</td><td>İçeceklerin enerji, şeker ve fiyatı</td></tr>
<tr><td>Hastalık maliyeti, engellilik ağırlıkları</td><td>Türkiye maliyet çalışmaları (USD'den TL'ye çevrilmiş, 2025 TL), GBD 2021</td><td>Sağlık harcaması ve "sağlıklı yaşam yılı" hesabı</td></tr>
<tr><td>Gelir dilimlerine göre harcama payları</td><td>TÜİK Hanehalkı Bütçe Araştırması 2025</td><td>Verginin gelir gruplarına dağılımı</td></tr></tbody></table></section>

<section id="yontem"><h2>4. Adım adım yöntem</h2>
<p>Hesap zinciri şöyle işler. Her kişi grubu (yaş × cinsiyet × gelir dilimi, toplam <b>170 grup</b>) için aynı adımlar yıl yıl tekrarlanır:</p>
<div class="steps"><div class="step"><b>1. Fiyat</b>vergi → raf fiyatı</div><div class="step"><b>2. Tüketim</b>fiyat → içilen miktar</div><div class="step"><b>3. Enerji</b>miktar → kcal</div><div class="step"><b>4. Kilo</b>kcal → kg</div><div class="step"><b>5. BKİ</b>kg → kategori</div><div class="step"><b>6. Hastalık</b>BKİ → diyabet, kalp, inme</div><div class="step"><b>7. Ekonomi</b>HALY, maliyet, gelir</div></div>

<h3>Hazırlık A – Kim ne kadar şekerli içecek içiyor?</h3>
<p><b>Ayran bu vekilde yok:</b> TBSA'da ayran süt ve süt ürünleri grubunda ("yoğurt, ayran"); 24 saatlik geri çağırmada "içecekler" altında ayrı kalem değildir. Vekil yine de abartılı olabileceğinden "tüketim %20 düşük" duyarlılık analizi eklendi.</p>
<p>TBSA şekerli içecekleri ayrı bir satırda vermiyor. 24 saatlik geri çağırmadaki "alkolsüz içecekler" toplamından su, çay, kahve ve şekersiz içecekleri çıkardık; kalan kısmı şekerli içecek <i>vekili</i> olarak aldık. Nüfus ortalaması yaklaşık <b>40 ml/gün</b> vergiye tabi içecek (gençlerde çok daha yüksek; örneğin 15–18 yaş erkeklerde yaklaşık 150 ml/gün ham vekil).</p>

<h3>Hazırlık B – Verginin kapsamına girmeyen kısmı ayırmak</h3>
<p>Vekil içinde <b>taze sıkılmış meyve ve sebze suları</b> da var; bunlar vergi dışı. Bunları TBSA'nın "tüketim sıklığı" tablolarından (Tablo 2.34–2.42) çıkardık:</p>
<ol><li>Her içecek için sıklık dağılımından haftalık porsiyon sayısı hesaplandı (her gün = 6,5; haftada 4–5 = 4,5; 2–3 = 2,5; haftada 1 = 1; ayda 1–3 = 0,46; ayda 1'den az = 0,12).</li>
<li>Taze meyve + sebze suyunun payı genel nüfusta <b>%17,5</b> bulundu (proje özetindeki değerle aynı).</li>
<li>Hazır meyve sularının %6'sı %100 meyve suyu kabul edilip vergi dışı sayıldı (Ipsos 2013).</li>
<li>Kalan pay = <b>vergiye tabi pay</b>. Genel değer yaklaşık %80,6.</li></ol>
<div class="ex"><b>Yaşa göre vergiye tabi pay.</b> Genç ve erkeklerde pay yüksek, çünkü kola, hazır meyve suyu ve soğuk çay içiyorlar; yaşlılarda taze sıkılmış meyve suyunun payı büyük.</div>
{table(pay_t)}
{C_PAY}
<p class="note">Varsayım: içeceklerin porsiyon hacimleri eşit kabul edildi.</p>

<h3>Hazırlık C – Başlangıç BKİ dağılımı</h3>
<p>TBSA 2017'de boy ve kilo <b>ölçülmüştü</b>: 15 yaş ve üzerinde obezite erkeklerde %24,6, kadınlarda %39,1. TÜİK 2025'in obezite oranı (%21,8; erkek %18,7, kadın %24,8) ise <b>kişinin kendi beyanına</b> dayanıyor ve daha düşük. İnsanlar kilolarını genelde olduğundan az söylediği için ölçülmüş veri daha güvenilirdir. <b>Ana analiz bu yüzden TBSA'nın ölçülmüş dağılımını başlangıç alır</b> (2025 nüfusuna uygulandığında 15 yaş ve üzeri obezite %33,3). TÜİK beyan değerine uydurma yalnızca bir duyarlılık analizidir (Bölüm 6).</p>

<h3>Adım 1 – Vergi fiyata ne kadar yansır?</h3>
<p>Verginin tamamı etikete yansımaz. Literatürde ortalama <b>yansıma oranı 0,822</b>: %10 ek vergi, raf fiyatında yaklaşık %8,2 artış demek. Bu değer ana analizde kullanılır. Türkiye için de test ettik (TÜİK aylık TÜFE verisi, 2018 ve 2020 ÖTV değişiklikleri), ancak <b>sonuç güvenilir olmadığı için</b> hem ana analizde hem duyarlılık analizlerinde kullanılmadı; ayrıntı Ek'te (Bölüm 11).</p>
<h3>Adım 2 – Fiyat artınca ne kadar az içilir?</h3>
<p>Fiyat esnekliği <b>−1,59</b>: fiyat %1 artarsa tüketim yaklaşık %1,59 azalır. %10 vergi için: %8,2 fiyat artışı × (−1,59) ≈ <b>−%13</b> tüketim. Kademeli vergide her ürün için şekerine göre litre başına TL eklenir ve ürüne göre fiyat artışı hesaplanır.</p>
<h3>Adım 3 – Kaç kalori azalır?</h3>
<p>Vergiye tabi içeceğin 100 ml'sinde ortalama <b>35,3 kcal</b> ve 8,4 g şeker var (14 üründen). Standart 330 ml'lik bir kutu yaklaşık <b>116,5 kcal</b> ve 27,8 g şeker demektir. Günlük enerji azalması = içilen miktar × vergiye tabi pay × enerji yoğunluğu × tüketim azalması.</p>
{C_CHAIN}
<h3>Adım 4 – Kilo ne kadar değişir?</h3>
<p>Hall ve arkadaşlarının dinamik modeline göre uzun vadede günlük <b>22 kcal'lik fark 1 kg</b> eder. Değişimin yarısı ilk yılda, %95'i üç yılda gerçekleşir. Kilo etkisi <b>15–19 yaş dahil tüm yaşlara</b> uygulandı (en çok içen grup bu); Hall'ün yetişkin kuralı bu yaşta yaklaşık olarak kullanıldı. Büyüyen ergenlerde aynı enerji farkı daha az kiloya dönüşebileceği için etki bu grupta biraz fazla tahmin edilmiş olabilir.</p>
<div class="ex"><b>Örnek (elle hesap): günde 1 kutu (330 ml) şekerli içecek içen yetişkin</b><br>
S1 (%10 vergi): fiyat +%8,2 → tüketim −%13,1 → −15,2 kcal/gün → uzun vadede <b>−0,69 kg</b><br>
S2 (%20 vergi): fiyat +%16,4 → tüketim −%26,1 → −30,5 kcal/gün → uzun vadede <b>−1,38 kg</b><br>
Nüfus ortalamasında içilen miktar çok daha az olduğu için ortalama kilo farkı yalnızca yaklaşık 0,1–0,2 kg'dır.</div>
{C_KUTU}
<h3>Adım 5 – Kilo değişimi BKİ kategorisini nasıl etkiler?</h3>
<p>BKİ = kilo / boy². Her yaş-cinsiyet grubunun ortalama boyu TBSA'dan alındı (örn. 19–30 yaş erkek 174,7 cm, 51–64 yaş kadın 155,0 cm). Kilo değişince BKİ dağılımı kayar; bazı kişiler obezden fazla kiloluya, fazla kiloludan normale geçer. 15–18 yaşta TBSA, BKİ kategorilerini WHO'nun yaşa göre BKİ z-skoruyla verir (fazla kilolu > +1 SD, obez > +2 SD); bu yaş grubunda eşik BKİ değerlerini WHO 2007 referansından aldık (17 yaş: erkek 24,3 ve 28,6; kız 24,5 ve 29,3).</p>
<h3>Adım 6 – BKİ kategorisi hastalık riskini nasıl etkiler?</h3>
<p>Üç hastalık izlenir: <b>Tip 2 diyabet, iskemik kalp hastalığı (İKH), iskemik inme.</b> Fazla kilolu ve obez kişilerde riskler normal kiloluya göre kat kat yüksektir (örneğin obez kadında diyabet riski 12,4 kat, obez erkekte 6,7 kat; kalp hastalığı için obez kadında 3,1 kat). Kategori dağılımı değişince yeni hastalık sayısındaki düşüş şu formülle bulunur (<i>PIF</i>): yeni hastalık hızı × (yeni risk ortalaması / eski risk ortalaması).</p>
<p><b>Her hastalık kendi yaşam tablosunda, diğerlerinden bağımsız ilerler:</b> hastalığı olmayan → hastalıklı → ölü. Bir kişi aynı anda hem diyabetli hem kalp hastası olabilir; her hastalığın tablosunda diğer nedenlerden ölüm ortak alınır. Bu, Avustralya ACE-Obesity çalışmaları ve Veerman ve arkadaşlarının şeker vergisi modelleriyle aynı yapıdır. Hastalıklar arası etkileşim (ör. diyabetli kişide kalp hastalığı riskinin yüksek olması) modellenmemiştir.</p>
<h3>Adım 7 – Ekonomi ve eşitlik</h3>
<ul><li><b>HALY (sağlıkla ayarlanmış yaşam yılı):</b> Hastalıklı geçirilen yıllar, hastalığın engellilik ağırlığı kadar eksik sayılır (diyabet 0,049; kalp hastalığı ortalama 0,095; inme 0,309). 1 HALY ≈ bir kişinin bir yılını tam sağlıklı yaşaması. Etki büyüklüğü <b>toplam</b> ve <b>100.000 kişi başına</b> verilir.</li>
<li><b>Sağlık harcaması:</b> Yıllık maliyet diyabet için yaklaşık 22.100 TL, kalp hastalığı için ilk yıl 225.000 TL ve sonraki yıllar 33.300 TL, inme için 123.900 TL (2025 TL; çalışmaların dolar değerleri o yılın kuru ve TÜFE ile çevrildi).</li>
<li><b>İdari maliyet:</b> Verginin toplanması ve denetlenmesi de maliyettir. Vergi gelirinin %1'i olarak varsaydık (literatürden doğrulanacak). <b>Net sağlık harcaması tasarrufu = sağlık tasarrufu − idari maliyet.</b> Long ve ark. (2015) ABD için idari maliyeti 51 milyon dolar, vergi gelirini 12,5 milyar dolar alır (yaklaşık %0,4); %1 temkinli bir varsayımdır.</li>
<li><b>Vergi geliri</b> bir sağlık kazancı değil, vergi ödeyenden devlete para aktarımıdır; sağlık tasarrufuyla toplanmaz.</li>
<li><b>İskonto:</b> Gelecekteki değerler yıllık %3 ile bugüne indirilir.</li>
<li><b>Gelir dilimleri:</b> Hane gelirine göre 5 eşit grup. Şekerli içeceğin gıda harcamasındaki payı (%2,9) tüm gruplarda aynı varsayıldı.</li></ul>

<h3>Belirsizliği nasıl yansıtıyoruz? (Monte Carlo)</h3>
<p>Bütün sayıların (esneklik, yansıma, göreli risk, maliyet...) literatürde bir aralığı var. Bu yüzden hesap zinciri <b>2.000 kez</b> çalıştırılır; her seferinde bu aralıklardan rastgele değerler seçilir. Sonuçlar "ortalama [alt; üst]" şeklinde verilir: köşeli parantezdeki aralık, denemelerin %95'inin içinde kaldığı alandır.</p>
<h3>Yöntem notları (sık sorulan noktalar)</h3>
<ol>
<li><b>Diğer nedenlerden ölüm:</b> GBD 2023 Türkiye "tüm nedenler" ölüm hızından (yaş × cinsiyet); TÜİK yaşam tablosu kullanılmadı. Her hastalığın tablosunda diğer nedenlerden ölüm = tüm nedenler − <b>o hastalığın kendi ölümü</b> (diğer iki hastalığın ölümleri "diğer nedenler" içinde kalır).</li>
<li><b>Vaka ölüm hızı:</b> GBD hastalığa bağlı ölüm hızı ÷ GBD prevalans hızı (basit oran; DisMod kullanılmadı). <b>İyileşme (remisyon) yok:</b> hastalıklı kişi hastalıklı kalır ya da ölür. <b>Yeni vaka hızı:</b> GBD hızı toplam nüfus başınadır; modelde hastalığı olmayanlara uygulanırken (1 − prevalans)'a bölünerek risk altındaki nüfus başına hıza çevrilir. Böylece başlangıç yılı yeni vakalar GBD toplamıyla uyumlu çıkar (Bölüm 7).</li>
<li><b>Kademeli vergide fiyat artışı (S3):</b> Her ürün için litre başına vergi (≥8 g şeker: 5,67 TL; 5–8 g: yarısı; &lt;5 g: yok) × (1 + KDV) × yansıma ÷ <b>o ürünün kendi raf fiyatı</b> = ürün düzeyinde yüzde fiyat artışı; 14 ürünün eşit ağırlıklı ortalaması alınır. Tek bir medyan fiyat (88,7 TL/L) kullanılmadı.</li>
<li><b>Fiyat yılı:</b> Raf fiyatları Aralık 2026'ya (Migros, 07.12.2026), kademe tutarı (5,67 TL/L), hastalık maliyetleri ve nüfus ise 2025 fiyat düzeyine/yılına aittir. Aynı fiyat yılında hesaplamak için raf fiyatları TÜFE artışıyla (2025 ortalamasından Aralık 2026'ya yaklaşık %30; <b>varsayım</b>, ÷1,30) 2025 fiyatına indirilir. Bu nedenle S3/S4'te yüzde fiyat artışı (dolayısıyla tüketim ve sağlık etkisi) deflatörsüz hesaba göre yaklaşık %30 daha büyük çıkar; S1/S2'de yüzde fiyat artışı fiyat düzeyinden bağımsızdır, ancak TL cinsinden vergi geliri ve vergi yükü paydası 2025 TL'ye iner (S2 geliri 283 → 218 milyar TL). Tüm parasal sonuçlar (maliyet tasarrufu, vergi geliri) böylece 2025 TL'dir.</li>
<li><b>Kilonun BKİ dağılımına aktarılması:</b> Her yaş × cinsiyet × gelir hücresinde BKİ <b>log-normal</b> kabul edilir (TBSA'daki iki eşik oranına uydurulur). Kilo değişimi BKİ farkına (kg ÷ boy²) çevrilir ve <b>tüm dağılım bu sabit farkla kaydırılır</b> (şekil korunur); kategori oranları kaydırılmış dağılımdan yeniden hesaplanır. Hücre içi tüketim farkı yok: ortalama tüketim herkese uygulanır.</li>
<li><b>Gecikme:</b> Kilo değişimi kademeli gerçekleşir (1. yılda %50, 3. yılda %95), ancak <b>BKİ'nin hastalık riskine yansıması gecikmesizdir</b> (aynı yıl). Gecikme duyarlılık analizinde denendi (Bölüm 6): 2 yıl gecikmede HALY yaklaşık %9, 5 yıl gecikmede yaklaşık %22 azalır.</li>
<li><b>S4'te %20–45 şeker azaltma:</b> Bir kaynağa dayandırılmadı, <b>varsayımdır</b> (tek biçimli dağılım).</li>
<li><b>Sağlık harcaması:</b> Yalnızca modellenen üç hastalığın maliyeti var. Uzayan yaşamda üç hastalık dışındaki sağlık harcamaları dahil edilmedi; dahil edilseydi net tasarruf daha düşük olurdu.</li>
<li><b>Belirsizlik dağılımları:</b> Şekerli içecek tüketimi (vekil) olasılıksal analizde <b>örneklenmedi</b> (TBSA nokta değerleri); belirsizliği yalnızca duyarlılık analizlerinde (vergiye tabi pay %70/%90, vekil %20 düşük) taşınır. Hastalık maliyetleri <b>gamma</b> dağılımlı: ortalama temel değer, değişim katsayısı 0,25 (%95 aralık ortalamanın yaklaşık 0,57–1,55 katı). İdari maliyet gamma (ortalama %1, katsayı 0,5).</li></ol></section>

<section id="bulgu"><h2>5. Bulgular</h2>
<h3>5.1 Ana sonuçlar (vergi yoksa durumuna göre fark)</h3>
<p>Şekil metinleri İngilizcedir. Köşeli parantez %95 belirsizlik aralığıdır. Parasal değerler bugüne indirilmiş (%3) milyar TL'dir. HALY: kazanılan sağlıklı yaşam yılı (toplam). <b>Obez kişi sayısı yalnızca 10. ve 20. yıl sonu için verilir;</b> yaşam boyu ufkunda "ufuk sonu" olmadığından bu sütun boştur (86 yılın toplamı "kişi-yıl" olduğundan kişi sayısı gibi okunmaz).</p>
{C_MAIN}
{C_CASES}
{C_HOR}
{main_blocks}
{C_MONEY}
<p class="note">S3 ve S4'ün vergi geliri, vergi etkisi düşük olduğu için S2'den çok daha düşüktür. S5'in sağlık sonuçları S2 ile aynıdır (gelirin geri verilmesinin sağlık etkisi modellenmedi).</p>
<div class="box warn"><b class="t">Net tasarruf ilk yıllarda negatif olabilir</b>S2'de 10 yıllık net sağlık tasarrufu yaklaşık 1,7 milyar TL ve %95 aralığı eksiyi kapsıyor [−0,1; 3,6]; çünkü hastalık önlemenin parası yıllar içinde birikir, idari maliyet ise baştan gelir. 20 yılda net tasarruf pozitif (6,8 [2,4; 12,4]).</div>
<h3>5.2 Obezite zaman içinde</h3>
{IMG1}
<p>Sol grafikte çizgiler neredeyse iç içe: vergi bir kitleyi tek başına değiştirmiyor. Yükselme, 2025'te 15 yaş ve üzeri olan <i>sabit bir grubun yaşlanmasından</i> kaynaklanıyor; vergiyle ilgisi yok. Sağdaki grafik farkı gösteriyor. Fark <b>10. yılda (2035) zirve yapıyor</b> (S1 0,17; S2 0,33; S3 0,13; S4 0,45 yüzde puan) ve zirvenin %95'i içinde 3. ile 21. yıllar arasında kalıyor; 40. yılda zirvenin yaklaşık %72'sine iniyor (S2: 0,24). Kademeli vergi ve şeker azaltma (S4) en büyük etkiyi veriyor.</p>
<h3>5.3 Gelir gruplarına dağılım (dağılımsal etki analizi)</h3>
{table(eq_t, "wide")}
<p class="note">Yük = ödenen ek vergi / toplam harcama. HALY kazancı 100.000 kişi başına, yaşam boyu.</p>
{IMG2}
{C_EQ}
<ul><li><b>Vergi geriye dönük (regresif):</b> Düşük gelirli haneler gelirlerinin daha büyük kısmını gıdaya harcadığı için aynı vergiyi harcamalarının daha büyük payı olarak öder (S2: en düşük dilim %0,12, en yüksek %0,05; yaklaşık 2,4 kat). Mutlak olarak zengin hane daha çok öder, çünkü daha çok içer.</li>
<li><b>Sağlık kazancı üst gelir diliminde daha yüksek görünüyor</b> (en düşük dilim en yüksek dilimin yaklaşık yarısı kadar). Bu bir <b>varsayım sonucudur:</b> tüketim harcama payıyla orantılı alındı (zengin daha çok içiyor), fiyat tepkisi ve hastalık riski bütün gruplarda aynı kabul edildi.</li>
<li><b>S5:</b> En düşük gelirli grup, ödediği verginin üstünde para geri aldığı için net kazançlı (harcamasının yaklaşık %0,8'i). 2.–5. dilimler yine vergi öder; yani tam eşitlik değil, en düşük dilim için yükün tersine çevrilmesidir.</li></ul>
<h4>Gelire göre farklı fiyat esnekliği (duyarlılık senaryosu)</h4>
<p>Brezilya'dan gelire göre ayrılmış tek kanıta göre yoksulların fiyata tepkisi daha güçlü (−1,03) ve yoksul olmayanlarınki daha zayıf (−0,63). 1. ve 2. gelir dilimini "yoksul", diğerlerini "yoksul olmayan" sayarak S2'yi yeniden çalıştırdık. Bu iki değerin <b>oranını koruduk, ancak tüketim ağırlıklı ortalamayı ana analizdeki −1,59'a ölçekledik</b> (yoksul ≈ −2,18; yoksul olmayan ≈ −1,33); böylece senaryo yalnızca tepkinin gruplara dağılımını değiştirir, ortalama tepkiyi değil:</p>
{table(br, "wide")}
<p class="note">Bu esneklikler Brezilya verisidir; Türkiye için gelire göre esneklik tahmini yoktur. Bu senaryoda sağlık kazancı gelirle doğrusal artmaz: <b>en yüksek kazanç Q2'dedir (175), Q5'te değil (171)</b>; Q1 132, Q3 122, Q4 140. Q2, en zengin dilimi geçer; en düşük kazanç Q3'tedir ve Q1 onu da geçer. Bu kırılma esnekliğin basamak biçiminde verilmesinden doğar: Q1–Q2'ye yüksek (≈ −2,18), Q3–Q5'e düşük (≈ −1,33) esneklik atandı; kazanç yaklaşık tüketim × esneklik olduğundan Q2→Q3'te esneklik düşünce kazanç düşer. Yani örüntü <b>gerçek bir gelir–tepki ilişkisi değil, "alt %40 = yoksul" varsayımının yapay sonucudur</b> (yalnızca Q1–Q5 karşılaştırmak tabloyu eksik anlatır). En düşük dilimin kazancı en yüksek dilimin yaklaşık %77'sine çıkıyor (ana analizde %47: fark daralıyor ama tersine dönmüyor); vergi yükü oranı 2,35'ten 1,9'a iniyor. Sağlık kazancının gelirle değişimi büyük ölçüde varsayım sonucudur.</p>
<h4>Gelir dilimine göre tüketim varsayımı (veri eksikliği ve sınır senaryolar)</h4>
<p><b>Veri durumu:</b> TÜİK HBA 2025 kalite raporunda yalnızca 13 ana harcama grubu bulunur; alkolsüz içecek harcamasının gelir grubuna göre ayrıntılı tablosu elimizde yoktur (parametre tablosundaki <code>softdrink_share_by_quintile</code> satırı boştur; ayrıntılı tablo TÜİK'ten özel talep gerektirir). Bu yüzden ana analizde geçici çözüm kullanıldı (şekerli içeceğin gıda harcamasındaki payı tüm dilimlerde sabit) ve gelir dilimi bulguları <b>bu varsayımdan bağımsız değil</b>. Yönünü bilmediğimiz için iki sınır senaryo çalıştırıldı; toplam tüketim her üçünde aynıdır, yalnızca şekerli içeceğin dilimlere dağılımı değişir:</p>
{table(eqa_t, "wide")}
<p class="note">Sınır 1'de şekerli içeceğin toplam tüketimdeki payı dilimler arasında sabittir: vergi yükü eşit (%0,07), ancak zengin dilim daha çok içtiği için sağlık kazancı çok daha yüksektir (Q1/Q5 = 0,20). Sınır 2'de kişi başı tüketim eşittir: yük belirgin biçimde regresif (Q1/Q5 ≈ 5,0), sağlık kazancı dilimler arasında eşittir. Ana analiz (yük oranı 2,35; kazanç oranı 0,47) ikisinin arasındadır. <b>Sonuç:</b> vergi yükünün geriye dönük olup olmadığı ve sağlık kazancının hangi dilimde yoğunlaştığı, dilime göre tüketim verisi gelene kadar kesin söylenemez; yalnızca bu aralık (yük oranı 1,0–5,0; kazanç oranı 0,2–1,0) raporlanabilir. Bu bölüm tam bir genişletilmiş maliyet-etkililik analizi (ECEA) değil, ECEA'nın yalnızca iki bileşeninin (dilime göre vergi yükü ve sağlık kazancı) <b>dağılımsal etki analizi</b>dir; finansal risk koruması modellenmemiştir.</p>
<h3>5.4 Hangi sayılar sonucu en çok etkiliyor?</h3>
{IMG3}
<p>Sonucu en çok etkileyen belirsiz değer <b>fiyat esnekliği</b>, yani insanların fiyat artışına ne kadar tepki verdiği.</p></section>

<section id="duyarlilik"><h2>6. Sonuç hangi varsayıma bağlı? (duyarlılık analizleri)</h2>
<p>%20 vergide (S2) her satırda <b>tek bir varsayım</b> değişir, diğerleri ana analizle aynı kalır:</p>
{C_SENS}
{table(alt, "wide")}
<ul><li><b>Aralığın uçları:</b> Yaşam boyu HALY'nin tek yönlü analizlerdeki aralığı 40.252 ile 315.141'dir. Üst uç <b>iskonto oranı %0</b> satırından gelir. Alt uç (<b>40.252</b>) <b>Brezilya yoksul olmayan esnekliği (−0,63, sabit değer)</b> satırındandır; muhafazakâr esneklik (−0,67; 42.879) buna çok yakındır. İkisi de esneklik varsayımının etkiyi ana analizin yaklaşık %40–42'sine indirdiği durumlardır.</li>
<li><b>En çok oynatan:</b> iskonto oranı (%0'da HALY yaklaşık 3,1 kat, %5'te 0,55 kat) ve fiyat esnekliği (−0,63 ile −3,78 arasında HALY 40.000–241.000).</li>
<li><b>Tüketim vekili:</b> %20 düşük olursa HALY yaklaşık %20 azalır (81.000).</li>
<li><b>Risk gecikmesi:</b> BKİ değişiminin hastalık riskine 2 yıl gecikmeyle yansıması HALY'yi %9 (92.000), 5 yıl gecikmeyle %22 (79.000) azaltır. Ana analizde gecikme yok.</li>
<li><b>Orta düzey:</b> vergiye tabi pay %70/%90 (yaklaşık −%12 / +%13), göreli risklerin %25 düşük olması (−%12), meyve suyuna ikame (−%8).</li>
<li><b>Ayran ikamesi:</b> Azalan hacmin %25'i ayranla yer değiştirirse HALY %23, %50'si ise %45 azalır. Ayranın enerjisi (32 kcal/100 ml) şekerli içeceklere (35 kcal/100 ml) çok yakın olduğu için kalori kazancının büyük kısmı geri gelir. <b>Çapraz esneklik literatürde olmadığından bu bir varsayım senaryosudur.</b></li>
<li><b>Maliyet çevirisi:</b> dolar değerleriyle ya da 2026 TL çalışmalarıyla hesaplansa bile sonuç yönü değişmiyor.</li>
<li><b>Başlangıç obezite:</b> TÜİK beyan düzeyine çekmek HALY'yi azaltmıyor, tersine yaklaşık %21 artırıyor. Nedeni: hastalık hızları (GBD) sabit tutulduğundan, başlangıçta daha az obez varsayılınca nüfusun ortalama göreli riski düşer (diyabet için 4,77'den 3,73'e) ve aynı kilo kaybı hastalık hızında daha büyük bir yüzde düşüşe yol açar (PIF'in paydası, yani başlangıçtaki ortalama göreli risk küçülür). Aynı BKİ kayması, tam etkide yıllık diyabet insidansını ana analizde %0,73, beyana dayalı kalibrasyonda %0,86 azaltır (yaklaşık %18 daha büyük; kalp hastalığı %0,12 → %0,15, inme %0,07 → %0,08); GBD'den gelen sabit vaka sayısına uygulandığında önlenen vaka ve HALY artar, önlenen obez kişi sayısı ise biraz azalır (206.869 → 198.160). Yani artış mekanik bir sonuçtur, kalibrasyonun daha güçlü bir etki bulması değildir. Ölçülmüş obeziteyi baz almak etkiyi şişirmiyor.</li></ul>
<h3>Muhafazakâr esneklik (−0,67) altında tüm senaryolar</h3>
<p>Türkiye'de insanların fiyat artışına tepkisi meta-analiz ortalamasından (−1,59) daha zayıf olabilir. Bu yüzden muhafazakâr esneklikle (Afshin ve ark. 2017; −0,67) tüm senaryoları yeniden çalıştırdık. <b>Tartışmada vurgulanması gereken nokta budur:</b></p>
{C_CONS}
{table(cons, "wide")}
<p class="note">Duyarlılık tablosundaki "muhafazakâr" satırı bu tabloyla aynıdır (esneklik belirsizliğiyle örneklenmiştir); tablodaki diğer esneklik alternatifleri sabit değerdir ve esneklik belirsizliğini içermediği için aralıkları daha dardır. Muhafazakâr esneklikte %20 vergide yaşam boyu HALY ve önlenen diyabet yaklaşık %58 azalıyor (HALY 43 bin, ana analizde 101 bin) ve net sağlık tasarrufunun %95 aralığının alt sınırı sıfıra çok yakın [0,3; 15,8]. Kademeli vergi ve şeker azaltma (S4), vergiye değil üretici davranışına dayandığı için esnekliğe çok daha az duyarlı.</p>
<h3>Daha yüksek tüketim (vekil tüketimin 1,5 ve 2 katı)</h3>
<p>Ana analizde vergiye tabi tüketim TBSA 2017'nin vekilinden gelir ve nüfus ortalaması günde yalnızca yaklaşık 40 ml'dir; bu değer düşük olabilir (vekilde yer almayan içecekler, geri çağırmada eksik bildirim, 2017'den bu yana değişim). Bu yüzden vergiye tabi tüketimi tüm hücrelerde 1,5 ve 2 katı alıp tüm senaryoları yeniden çalıştırdık; diğer her şey ana analizle aynıdır:</p>
{table(hi_c, "wide")}
<p class="note">Etki tüketimle neredeyse doğrusal ölçeklenir: %20 vergide yaşam boyu HALY 101 binden 152 bine (1,5×) ve 203 bine (2×) çıkar; %10 vergide 2× tüketim, ana analizdeki %20 verginin sağlık etkisine eşittir (101 bin). Net sağlık tasarrufu ve vergi geliri de artar. Yani vekil tüketim <b>düşük ölçülmüşse ana analiz etkiyi hafife alır</b>; abartılmışsa (−%20 satırı) abartır. Bu belirsizlik muhafazakâr esneklikle (−0,67; HALY 43 bin) ters yönde çalışır; iki varsayım birlikte değiştirilmedi.</p>
<h3>S4'ün şeker azaltımı varsayımı ve eşit fiyat artışlı kademeli vergi</h3>
<p>S4'ün üstünlüğü, kaynağa dayanmayan %20–45 şeker azaltımı varsayımına bağlıdır; ayrıca S3/S4 fiyatı S2'den çok daha az artırdığı için S2 ile karşılaştırma tasarım farkını fiyat farkından ayırmaz. İki ek analiz yaptık: (1) S4'te şeker azaltımını %5, %10, %15 sabit almak; (2) <b>kademe tutarlarını</b> her denemede ürünlerin ortalama fiyat artışı S2'ninki (%20 vergi; %16,5) ile aynı olacak şekilde ölçeklemek (çarpan ≈ 2,9; üst kademe ≈ 16,3 TL/L, 2025 fiyatı):</p>
{table(s4a, "wide")}
<ul><li><b>Şeker azaltımı:</b> Azaltım %5 iken S4 zaten S3'ten iyidir (HALY 57 bin, S3: 41 bin), ancak etki azaltımla büyür: %10'da 69 bin, %15'te 86 bin. <b>S4, %20 vergiyi (S2; 101 bin) ancak yaklaşık %20 ve üzeri şeker azaltımında geçer;</b> ana analizdeki 138 bin, %20–45 varsayımının sonucudur. %10 ile %15 satırlarının fiyat ve gelir sütunları aynıdır, çünkü iki azaltımda da ürünler aynı kademelere düşer; yalnızca enerji farkı büyür.</li>
<li><b>Eşit fiyat artışı:</b> Aynı fiyat artışında kademeli vergi (S3-eşit), S2 ile aynı hacim azalmasını (−%26,1) verir ama enerji tüketimini daha çok düşürür (−107,5 kcal/L; S2: −92,5), çünkü şekeri ve enerjisi yüksek ürünlere daha fazla vergi biner. Sonuç: HALY 118 bin (S2: 101 bin; yaklaşık %16 fazla), vergi geliri ise yaklaşık yarısı (115 milyar TL; S2: 218). S4-eşit (şeker azaltımıyla) 130–168 bin HALY verir; reformülasyon kademeleri düşürdüğü için fiyat artışı %13,8 (sabit %10) ve %8,8'e (U(%20; %45)) iner.</li>
<li><b>Dikkat:</b> Bu karşılaştırmalar, tüketimin 14 vergiye tabi ürün arasında eşit dağıldığı varsayımına bağlıdır (satış payı verisi yok); sabit r değerleri tüm ürünlere aynı oranda uygulanır; eşit fiyat artışı için gereken ≈ 16 TL/L tutar, ana kademe önerisinin (5,67 TL/L) yaklaşık 3 katıdır ve uygulanabilirliği ayrıca tartışılmalıdır.</li></ul></section>

<section id="dogrulama"><h2>7. Kontroller: model doğru çalışıyor mu?</h2>
<table><thead><tr><th>Kontrol</th><th>Modelde</th><th>Referans</th><th>Sonuç</th></tr></thead><tbody>
<tr><td>Başlangıç obezite, ana analiz</td><td>%33,3 (erkek %25,7 / kadın %40,9)</td><td>TBSA ölçülmüş (15+): erkek %24,6 / kadın %39,1</td><td>Yaklaşık (2025 nüfus ağırlıklarıyla)</td></tr>
<tr><td>Başlangıç obezite, duyarlılık</td><td>%21,8 (erkek %18,7 / kadın %24,8)</td><td>TÜİK 2025 (beyan)</td><td>Tuttu</td></tr>
<tr><td>Diyabet sayısı</td><td>9,01 milyon (15+ nüfusun %13,1'i)</td><td>GBD 8,66 milyon; TÜİK beyanı %11,9</td><td>Yaklaşık, biraz yüksek</td></tr>
<tr><td>Başlangıç yılı yeni diyabet vakası</td><td>370.433 (%1 yüksek)</td><td>GBD 2023: 367.047</td><td>Tuttu</td></tr>
<tr><td>Başlangıç yılı yeni kalp hastalığı vakası</td><td>239.799 (%5 yüksek)</td><td>GBD 2023: 227.450</td><td>Tuttu</td></tr>
<tr><td>Başlangıç yılı yeni inme vakası</td><td>61.831 (%5 yüksek)</td><td>GBD 2023: 58.637</td><td>Tuttu</td></tr>
<tr><td>Elle hesap: günde 1 kutu, S1 / S2</td><td>−0,692 / −1,384 kg</td><td>Parametre dosyasındaki elle hesap</td><td>Birebir tuttu</td></tr>
<tr><td>Günde −40 kcal için kilo (Hall 2011)</td><td>1. yıl −0,91 kg; 5. yıl −1,82 kg</td><td>−1 kg; −1,8 kg</td><td>Tuttu</td></tr>
<tr><td>%10 vergide tüketim azalması (formül = Monte Carlo ortalaması)</td><td>−%13,1</td><td>Andreyeva −%14,6; Teng −%10</td><td>Aynı büyüklükte</td></tr>
<tr><td>%20 vergide tüketim azalması (formül = Monte Carlo ortalaması)</td><td>−%26,1</td><td>%10 vergideki değerin iki katı (doğrusal yaklaşım)</td><td>Tuttu</td></tr></tbody></table>
<h3>Türkiye için önceki tahminle (OP74, 2016) karşılaştırma</h3>
<p>OP74, 35 yaş ve üzeri sabit bir grupta <b>2011'den 2031'e (20 yıl)</b> kaç kişi daha az obez olacağını tahmin etmişti. Karşılaştırmayı <b>başlangıçta 35 yaş ve üzeri olan grup</b> için ve <b>20. yıl</b> için yaptık:</p>
{table(op)}
{C_OP}
<p>Obezite yaygınlığındaki <b>göreli azalmayı</b> da karşılaştırdık (kişi sayısından bağımsız):</p>
{table(rel_t)}
<div class="box warn"><b class="t">Karşılaştırmanın sınırı</b>Göreli azalma OP74'ün %0,7'siyle aynı büyüklükte; kişi sayısında erkeklerde 1,1 kat, kadınlarda 0,7–0,8 kat. OP74 yalnızca bir kongre özeti olduğundan girdileri doğrulanmış değil; bu karşılaştırma bir kesin doğrulama değil, büyüklük kontrolüdür.</div></section>

<section id="yorum"><h2>8. Şeker vergisi mantıklı mı?</h2>
<p>Modelin sonuçlarına göre (2.000 deneme):</p>
{table(dec_t, "wide")}
<p class="note">Vergi geliri sağlık kazancı değil, transferdir; bu yüzden sağlık tasarrufuyla toplanmadı ve oranlanmadı. S3/S4'te gelir düşük çünkü vergilenen litre az.</p>
<ol><li><b>Sağlık açısından olumlu, etki sınırlı:</b> Yaşam boyu ufkunda her denemede sağlıklı yaşam yılı kazancı ve net sağlık harcaması tasarrufu pozitif; 20 yıllık net tasarruf da %95 aralığında pozitif. %20 vergide 10. yılda yaklaşık 207 bin kişi daha az obez (obez sayısının yaklaşık %0,9'u) ve yaşam boyu yaklaşık 64 bin diyabet vakası önlenir. Türkiye'de tepki daha zayıfsa bu etki yarıdan azına düşer.</li>
<li><b>Tek başına obezite çözümü değil.</b> Vergi bir tamamlayıcı önlemdir.</li>
<li><b>Mali açıdan:</b> Net sağlık tasarrufu yaklaşık 21 milyar TL; vergi geliri ise yaklaşık 218 milyar TL'dir (2025 TL) ve bu gelirin nereye harcandığı sonucu belirler. Sağlık tasarrufu vergiyi gerekçelendiren ana kalem değildir.</li>
<li><b>Adalet açısından:</b> Düz yüzdeli vergi düşük gelirliyi orantılı olarak daha çok yükler. Gelirin düşük gelirli gruba geri verilmesi (S5) bu grup için yükü kazanca çevirir.</li>
<li><b>Hangi tasarım?</b> Sağlık sonucu en güçlü olan S4 (kademeli vergi + şekeri azaltan üreticiler), ama bu şeker azaltma varsayımına bağlı ve vergi geliri en düşük senaryo.</li></ol>
<div class="box warn"><b class="t">Bu bir politika önerisi değildir</b>Sınırlılıklar giderilmeden ve varsayımlar onaylanmadan "mantıklıdır" ya da "değildir" demek için erken. Model, yaklaşımın <i>sağlık yönünden olumlu ve sınırlı</i> olduğunu gösteriyor.</div></section>

<section id="sinir"><h2>9. Sınırlılıklar ve eksikler</h2>
<ul>
<li><b>Gözlenmiş sonuç yok:</b> Sonuçlar literatürdeki esneklik ve risk değerlerine dayanır.</li>
<li><b>Fiyat tepkisi belirsiz ve Türkiye'de daha zayıf olabilir:</b> Ana analiz meta-analiz esnekliğini (−1,59) kullanır. Muhafazakâr esneklikte (−0,67) etki yarıdan azına düşer ve net tasarrufun alt sınırı sıfıra yaklaşır. Aynı esneklik tüm yaş, cinsiyet ve gelir gruplarına uygulanır; gelire göre farklı esneklik yalnızca duyarlılık senaryosudur ve Brezilya verisine dayanır.</li>
<li><b>Türkiye'ye özgü yansıma oranı belirlenemedi:</b> TÜİK TÜFE verisi (2016–2021) yalnızca grup düzeyinde (kola ve gazoz ayrı değil, madde ağırlıkları yok) ve kur ile COVID şokları aynı döneme denk geliyor; tahminler −0,2 ile 1,9 arasında. Analiz ek materyale taşındı (Bölüm 11); literatür değeri (0,822) kullanıldı.</li>
<li><b>İkame sınırlı ve varsayıma dayalı:</b> Meyve suyuna (çapraz esneklik 0,388) ve ayrana (azalan hacmin %25/%50'si; <b>ayran için çapraz esneklik literatürde yok</b>) kayma senaryo olarak denendi. Çay-şeker, tatlı gibi diğer geçişler yok. Ayranın enerjisi şekerli içeceklere çok yakın olduğu için bu senaryo etkiyi belirgin biçimde azaltır.</li>
<li><b>Kilo etkisi 15–19 yaşta Hall'ün yetişkin kuralıyla:</b> Büyüyen ergenlerde aynı enerji farkı daha az kiloya dönüşebilir; bu grupta etki biraz fazla tahmin edilmiş olabilir. Hall'ün çocuk modeli kullanılmadı. 15–18 yaş BKİ kategorileri WHO BKİ-yaş eşikleriyle (17 yaş) alındı. Ergenlerde hastalık riski hemen artmaz; kazanç kilo farkı yetişkinliğe taşındığında görünür ve kohort modeli bunu yakalar.</li>
<li><b>Tüketim vekili:</b> TBSA'da şekerli içecek ayrı bir değişken değil; hesaplanmış bir vekil. Ayran vekilde yok (süt grubunda). Vekil yine de abartılı olabilir (taze meyve suyu, limonata gibi kalemleri içerir); %20 düşük olduğunda HALY %20 azalır. <b>Sektör satış verisiyle (ör. MEYED) karşılaştırma yapılamadı.</b></li>
<li><b>Gelir dilimine göre şekerli içecek tüketimi verisi yok:</b> HBA kalite raporunda alkolsüz içeceğin gelir grubuna göre ayrıntısı bulunmadığı için dilime göre tüketim bir varsayımdır (ana: gıda harcamasıyla orantılı); iki sınır senaryo Bölüm 5.3'te. Gelir dilimi bulguları ECEA değil, dağılımsal etki analizidir (finansal risk koruması yok).</li>
<li><b>Ürünler eşit tüketiliyor:</b> Vergiye tabi 14 ürünün satış payı bilinmediği için eşit kabul edildi.</li>
<li><b>İyileşme yok:</b> Hastalıklı kişiler iyileşmez (remisyon yok); özellikle diyabette bu, hastalıklı yılları olduğundan uzun tutabilir.</li>
<li><b>BKİ–hastalık gecikmesi yok (ana analiz):</b> BKİ değişimi hastalık riskine hemen yansır; 2 ve 5 yıl gecikme duyarlılıkta denendi.</li>
<li><b>Başka hastalıkların sağlık harcaması yok:</b> Yaşam uzamasıyla artan üç hastalık dışı harcamalar dahil değil; dahil edilseydi net tasarruf daha düşük olurdu.</li>
<li><b>Tüketim vekili olasılıksal analizde örneklenmedi</b> (yalnızca duyarlılık analizlerinde).</li>
<li><b>S4'teki %20–45 şeker azaltma bir varsayımdır.</b></li>
<li><b>Hastalıklar arası etkileşim yok:</b> Hastalıklar paralel ve bağımsız; diyabetin kalp hastalığı riskini artırması gibi etkiler modellenmedi.</li>
<li><b>Başlangıç obezite 2017'den:</b> TBSA 2017 ölçümü 2025 nüfusuna uygulandı; 2017–2025 arasındaki obezite artışı dikkate alınmadı.</li>
<li><b>İdari maliyet varsayım:</b> Vergi gelirinin %1'i, temkinli bir varsayım (Long ve ark. 2015: ABD için 51 milyon dolar idari maliyet / 12,5 milyar dolar gelir ≈ %0,4). Kademeli vergide (şeker analizi gerektirir) daha yüksek olabilir.</li>
<li><b>Maliyet seçimi:</b> Dönüştürülmüş (USD'den TL) maliyetler temel alındı; 2026 TL çalışmaları daha düşük değerler veriyor ama sonuç yönünü değiştirmedi.</li>
<li><b>Hane geliri kişiye aktarıldı:</b> Hane büyüklüğü düzeltmesi yapılmadı.</li>
<li><b>OP74 karşılaştırması bir büyüklük kontrolüdür:</b> OP74'ün girdileri doğrulanmadı.</li></ul></section>

<section id="ek"><h2>10. Ek: makine öğrenmesi (isteğe bağlı)</h2>
<p>Raporun bütün sonuçları yukarıda anlatılan hesap zincirinden (simülatör) gelir. Ek olarak, bu hesap zincirinin hızlı bir kısayolu olarak bir <b>makine öğrenmesi emülatörü</b> eğittik (gradyan artırmalı karar ağaçları; 800 deneme × 170 kişi grubu). Gerçek hasta verisi olmadığı için eğitim örnekleri de simülatörden üretilir; model gerçeği değil simülatörü taklit eder ve ana sonuçların yerine geçmez.</p>
<ul><li>Eğitimde görmediği denemelerde, grup düzeyinde simülatöre uyum {f(ms.satir_R2_HGB.min())}–{f(ms.satir_R2_HGB.max())}, ülke toplamında {f(ms.toplam_R2_HGB.min())}–{f(ms.toplam_R2_HGB.max())} (1,00 = tam uyum). Yüzdeli vergi senaryolarında simülatörden ortalama sapma %{f(med_adv, 1)}.</li>
<li>Kademeli vergide (S3, S4) sağlık sonuçlarını makul tahmin etti ama <b>vergi gelirini yanlış</b> tahmin etti (%31–126 sapma). Bu yüzden ana sonuçlar simülatörden alındı.</li></ul></section>

<section id="ekyansima"><h2>11. Ek: Türkiye'ye özgü yansıma analizi (güvenilir değil)</h2>
<p>Verginin fiyata ne kadar yansıdığını Türkiye verisiyle tahmin etmeyi denedik. TÜİK'in aylık TÜFE verilerinde (2016–2021, COICOP 2018) iki vergi olayını kullandık: <b>1 Ocak 2018'de</b> kola dışındaki şekerli içeceklerin ve meyve sularının ilk kez %10 ÖTV'ye girmesi ve <b>26 Mart 2020'de</b> kolada ÖTV'nin %25'ten %35'e çıkması. Vergili grupların (meşrubat, meyve suyu) fiyatını vergisiz kontrol gruplarıyla (su, paketli gıda) karşılaştırdık (fark-içinde-fark). 2018-01, 2018-02 ve 2020-03 geçiş ayı olarak çıkarıldı. 72 ayın tamamı kullanıldı (2018-03 dosyası eklendi).</p>
<p><b>Meyve suyunda vergilenen pay:</b> Meyve ve sebze suları grubunda yalnızca vergilenen kısım için beklenen artış hesaplandı: %10 × <b>0,937</b> (Ipsos 2012: nektar %81,8 + meyveli içecek %11,9 vergili; %100 meyve suyu %6,3 muaf). Meşrubat grubunda beklenen artış 2018'de %10 × (1 − kola payı), 2020'de %8 × kola payı; kola payı madde ağırlıkları elimizde olmadığı için 0,40–0,70 aralığında denendi.</p>
<div class="box warn"><b class="t">Sonuç: Türkiye'ye özgü yansıma bu veriyle sağlam biçimde belirlenemedi</b>Tahminler yönteme göre −0,2 ile 1,9 arasında değişiyor (birleşik tahmin 0,22; %95 aralığı −0,10…0,61). Nedenleri: elimizde yalnızca grup endeksleri var (kola ve gazoz ayrı değil, grup içindeki paylar bilinmiyor); aynı dönemde 2018 kur şoku ve 2020 COVID dalgası var. <b>Bu tahmin ana analizde ve duyarlılık analizlerinde kullanılmadı;</b> literatür değeri (0,822) kullanıldı.</div>
{table(pt_t, "wide")}
{C_PT}
</section>

<section id="sozluk"><h2>12. Sözlük</h2><dl>
<dt>BKİ (beden kütle indeksi)</dt><dd>Kilo (kg) / boy² (m²). 25–29,9 fazla kilolu, 30 ve üzeri obez.</dd>
<dt>ÖTV, KDV</dt><dd>Özel Tüketim Vergisi (ürüne özel ek vergi) ve Katma Değer Vergisi.</dd>
<dt>Fiyat esnekliği</dt><dd>Fiyat %1 artınca tüketimin yüzde kaç değiştiği (−1,59: %1,59 azalır).</dd>
<dt>Vergi yansıma oranı</dt><dd>Verginin raf fiyatına yansıyan kısmı (0,822: %82'si).</dd>
<dt>HALY</dt><dd>Sağlıkla ayarlanmış yaşam yılı. Hastalıklı yıllar engellilik ağırlığı kadar eksik sayılır.</dd>
<dt>İKH</dt><dd>İskemik kalp hastalığı (koroner arter hastalığı, kalp krizi).</dd>
<dt>Göreli risk (RR)</dt><dd>Obez bir kişinin hastalanma riskinin normal kiloluya oranı.</dd>
<dt>PIF</dt><dd>Risk faktörünün (burada BKİ) dağılımı değişince hastalıkta önlenen oran.</dd>
<dt>Kohort</dt><dd>Aynı başlangıçtan izlenen kişi grubu. Burada 2025'te 15 yaş ve üzeri olanlar; yeni doğanlar dahil değil.</dd>
<dt>Kapalı kohort</dt><dd>Yeni kişi girmeyen, yalnızca yaşlanan ve ölen sabit grup.</dd>
<dt>Monte Carlo</dt><dd>Belirsiz sayılar için rastgele değerler seçip hesabı binlerce kez tekrarlama; sonuç aralığı verir.</dd>
<dt>Kalibrasyon</dt><dd>Modelin başlangıç değerlerini bilinen bir gerçek değere uydurma.</dd>
<dt>İskonto</dt><dd>Gelecekteki para ve sağlık kazancını bugünün değerine çevirmek (%3).</dd>
<dt>İdari maliyet</dt><dd>Verginin toplanması ve denetlenmesinin devlete maliyeti.</dd>
<dt>Transfer</dt><dd>Vergi ödeyenden devlete para aktarımı; sağlık kazancı değildir.</dd>
<dt>Simülatör</dt><dd>Parametreleri birbirine bağlayan hesap zinciri; bu raporun tüm sonuçları ondan gelir.</dd></dl>
<p class="note">Ayrıntılı teknik açıklama ve kod: <code>seker_vergisi_model.ipynb</code> ve <code>README.md</code> dosyalarında.</p></section>
</main></body></html>"""

_n = iter(range(1, 40))
HTML = re.sub(r"(<figcaption>)Şekil (?:[A-Z]|\d+)\.", lambda m: f"{m.group(1)}Şekil {next(_n)}.", HTML)
OUT.write_text(HTML, encoding="utf-8")
print("yazıldı:", OUT, round(OUT.stat().st_size / 1024), "KB")
