import re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "results"
OUT = ROOT / "report" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 11, "axes.titleweight": "bold"})
COL = {"S1": "#7bb7a8", "S2": "#0f6b5e", "S3": "#e0a458", "S4": "#c8553d", "S5": "#5c7aea"}
LAB = {"S1": "S1\n10% tax", "S2": "S2\n20% tax", "S3": "S3\ntiered", "S4": "S4\ntiered +\nreformulation"}
LABF = {"S1": "S1 10% tax", "S2": "S2 20% tax", "S3": "S3 tiered", "S4": "S4 tiered + reformulation"}
SCS = ["S1", "S2", "S3", "S4"]

def parse(s):
    n = [float(x.replace(",", "")) for x in re.findall(r"-?[\d,]*\.?\d+", str(s)) if x not in ("", ",")]
    return (n[0], n[1], n[2]) if len(n) >= 3 else (n[0], n[0], n[0])

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name, dpi=130, facecolor="white"); plt.close(fig)

def thou(v, d=0): return f"{v:,.{d}f}"
main = pd.read_csv(D / "ana_sonuc_tablosu.csv")
def get(h, sc, col): return parse(main[(main.Ufuk == h) & (main.Senaryo == sc)][col].iloc[0])

def bars(ax, vals, title, ylabel, scale=1.0):
    for i, sc in enumerate(SCS):
        m, lo, hi = (v / scale for v in vals[sc])
        ax.bar(i, m, color=COL[sc], yerr=[[m - lo], [hi - m]], capsize=4, edgecolor="white")
        ax.text(i, hi + 0.02 * (ax.get_ylim()[1] or 1), thou(m, 1 if m < 100 else 0) + "k", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(range(4)); ax.set_xticklabels([LAB[s] for s in SCS], fontsize=8)
    ax.set_title(title); ax.set_ylabel(ylabel); ax.margins(y=0.15)

pay = pd.read_csv(D / "vergiye_tabi_pay_yas_cinsiyet.csv")
fig, ax = plt.subplots(figsize=(6.5, 3.6)); w = 0.38
for j, (sx, c, en) in enumerate([("Erkek", "#0f6b5e", "Men"), ("Kadın", "#e0a458", "Women")]):
    d = pay[pay.cinsiyet == sx].set_index("yas").reindex(["15-18", "19-64", "65+"])
    ax.bar(np.arange(3) + (j - .5) * w, 100 * d.vergiye_tabi_pay, w, label=en, color=c)
    for x, v in zip(np.arange(3) + (j - .5) * w, 100 * d.vergiye_tabi_pay): ax.text(x, v + 1, f"{v:.0f}%", ha="center", fontsize=9)
ax.set_xticks(range(3)); ax.set_xticklabels(["15–18 y", "19–64 y", "65+ y"]); ax.set_ylim(0, 105)
ax.set_ylabel("Taxable share (%)"); ax.set_title("Share of sugary-drink intake that is taxable"); ax.legend(frameon=False)
save(fig, "e_pay.png")

se = pd.read_csv(D / "senaryo_etkileri.csv").set_index("senaryo")
cons = se.hacim_degisimi_pct.to_dict(); kcal_l = se.enerji_kcal_L.to_dict()
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].bar(range(4), [cons[s] for s in SCS], color=[COL[s] for s in SCS])
for i, s in enumerate(SCS): ax[0].text(i, cons[s] - 1.2, f"−{abs(cons[s]):.1f}%", ha="center", va="top", fontsize=9)
ax[0].set_ylim(-31, 2); ax[0].set_title("Change in taxable drink volume"); ax[0].set_ylabel("%")
ax[1].bar(range(4), [kcal_l[s] for s in SCS], color=[COL[s] for s in SCS])
for i, s in enumerate(SCS): ax[1].text(i, kcal_l[s] - 4, f"{kcal_l[s]:.1f}".replace("-", "−"), ha="center", va="top", fontsize=9)
ax[1].set_ylim(-140, 5); ax[1].set_title("Energy change per litre consumed"); ax[1].set_ylabel("kcal / litre")
for a in ax: a.set_xticks(range(4)); a.set_xticklabels([LAB[s] for s in SCS], fontsize=8); a.axhline(0, color="k", lw=.6)
save(fig, "e_chain.png")

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
bars(ax[0], {s: get("10 yıl", s, "Önlenen obez kişi (ufuk sonunda)") for s in SCS}, "Fewer people with obesity at year 10", "people (thousands)", 1e3)
bars(ax[1], {s: get("Yaşam boyu", s, "Önlenen T2D vakası") for s in SCS}, "Type 2 diabetes cases prevented (lifetime)", "cases (thousands)", 1e3)
bars(ax[2], {s: get("Yaşam boyu", s, "Kazanılan HALY (iskontolu)") for s in SCS}, "HALYs gained (lifetime)", "HALYs (thousands)", 1e3)
save(fig, "e_main.png")

fig, ax = plt.subplots(figsize=(7.5, 3.8)); bot = np.zeros(4)
for col, lab, c in [("Önlenen T2D vakası", "Type 2 diabetes", "#0f6b5e"), ("Önlenen İKH vakası", "Ischaemic heart disease", "#c8553d"), ("Önlenen inme vakası", "Ischaemic stroke", "#5c7aea")]:
    v = np.array([get("Yaşam boyu", s, col)[0] for s in SCS]) / 1e3
    ax.bar(range(4), v, bottom=bot, label=lab, color=c); bot += v
for i, t in enumerate(bot): ax.text(i, t + 1, f"{t:,.1f}k", ha="center", fontsize=9)
ax.set_xticks(range(4)); ax.set_xticklabels([LAB[s] for s in SCS], fontsize=8)
ax.set_ylabel("Cases prevented (thousands)"); ax.set_title("Lifetime cases prevented, by disease"); ax.legend(frameon=False); ax.margins(y=0.12)
save(fig, "e_cases.png")

fig, ax = plt.subplots(1, 2, figsize=(11, 3.8)); w = 0.2
for j, sc in enumerate(SCS):
    x = np.arange(3) + (j - 1.5) * w
    for colname, scale, a in [("Kazanılan HALY (iskontolu)", 1e3, ax[0]), ("Net maliyet tasarrufu (milyar TL, iskontolu)", 1, ax[1])]:
        vals = [get(h, sc, colname) for h in ("10 yıl", "20 yıl", "Yaşam boyu")]
        m = np.array([v[0] for v in vals]) / scale; lo = np.array([v[1] for v in vals]) / scale; hi = np.array([v[2] for v in vals]) / scale
        a.bar(x, m, w, color=COL[sc], label=LABF[sc], yerr=[m - lo, hi - m], capsize=2)
for a, t, y in [(ax[0], "HALYs gained", "HALYs (thousands)"), (ax[1], "Net health-care cost saving", "billion TL (discounted)")]:
    a.set_xticks(range(3)); a.set_xticklabels(["10 years", "20 years", "Lifetime"]); a.set_title(t); a.set_ylabel(y); a.axhline(0, color="k", lw=.6)
ax[0].legend(frameon=False, fontsize=8)
save(fig, "e_horizon.png")

fig, ax = plt.subplots(figsize=(8, 3.8)); w = 0.26
net = [get("Yaşam boyu", s, "Net maliyet tasarrufu (milyar TL, iskontolu)")[0] for s in SCS]
adm = [get("Yaşam boyu", s, "İdari maliyet (milyar TL, iskontolu)")[0] for s in SCS]
rev = [get("Yaşam boyu", s, "Vergi geliri (milyar TL, iskontolu; transfer)")[0] for s in SCS]
ax.bar(np.arange(4) - w, net, w, label="Net health-care cost saving (health gain)", color="#0f6b5e")
ax.bar(np.arange(4), adm, w, label="Administrative cost of the tax", color="#e0a458")
ax.bar(np.arange(4) + w, rev, w, label="Tax revenue (transfer, not a health gain)", color="#b0b8c4", hatch="//", edgecolor="white")
for i in range(4):
    for dx, v in [(-w, net[i]), (0, adm[i]), (w, rev[i])]: ax.text(i + dx, v + 4, f"{v:,.1f}", ha="center", fontsize=8)
ax.set_xticks(range(4)); ax.set_xticklabels([LAB[s] for s in SCS], fontsize=8)
ax.set_ylabel("billion TL (lifetime, discounted)"); ax.set_title("Health-care savings and tax revenue are different things"); ax.legend(frameon=False, fontsize=8); ax.margins(y=0.12)
save(fig, "e_money.png")

eq = pd.read_csv(D / "esitlik_tablosu.csv"); br = pd.read_csv(D / "esitlik_brezilya_esneklik.csv")
def q(sc, col): return [parse(v)[0] for v in eq[eq.Senaryo == sc][col]]
fig, ax = plt.subplots(1, 3, figsize=(14, 3.9)); x = np.arange(1, 6)
ax[0].bar(x - 0.2, q("S2", "Vergi yükü (% tüketim)"), 0.4, label="S2 20% tax", color=COL["S2"]); ax[0].bar(x + 0.2, q("S3", "Vergi yükü (% tüketim)"), 0.4, label="S3 tiered", color=COL["S3"])
ax[0].set_title("Tax burden (tax paid / expenditure)"); ax[0].set_ylabel("% of expenditure"); ax[0].legend(frameon=False)
ax[1].bar(x - 0.2, q("S2", "HALY kazancı / 100 bin (yaşam boyu)"), 0.4, label="S2 20% tax", color=COL["S2"]); ax[1].bar(x + 0.2, q("S3", "HALY kazancı / 100 bin (yaşam boyu)"), 0.4, label="S3 tiered", color=COL["S3"])
ax[1].set_title("Health gain (same elasticity)"); ax[1].set_ylabel("HALYs per 100,000"); ax[1].legend(frameon=False)
b1 = [parse(v)[0] for v in br["S2 (aynı esneklik) – HALY/100 bin"]]; b2 = [parse(v)[0] for v in br["S2 (gelire göre esneklik) – HALY/100 bin"]]
ax[2].bar(x - 0.2, b1, 0.4, label="Same elasticity (−1.59)", color=COL["S2"]); ax[2].bar(x + 0.2, b2, 0.4, label="Income-specific elasticity\n(Q1–Q2 −2.18; Q3–Q5 −1.33;\nmean −1.59)", color="#c8553d")
ax[2].set_title("S2 health gain by elasticity assumption", fontsize=10); ax[2].set_ylabel("HALYs per 100,000"); ax[2].legend(frameon=False, fontsize=8, loc="upper left"); ax[2].set_ylim(0, 230)
for a in ax: a.set_xticks(x); a.set_xticklabels(["1\n(lowest)", "2", "3", "4", "5\n(highest)"]); a.set_xlabel("Income quintile")
save(fig, "e_equity.png")

alt = pd.read_csv(D / "duyarlilik_analizleri.csv")
alt["m"] = [parse(v)[0] for v in alt["HALY (yaşam boyu)"]]; alt["lo"] = [parse(v)[1] for v in alt["HALY (yaşam boyu)"]]; alt["hi"] = [parse(v)[2] for v in alt["HALY (yaşam boyu)"]]
base = alt[alt.Grup == "Temel"].m.iloc[0]
EN = {"İskonto oranı %0": "Discount rate 0%", "İskonto oranı %5": "Discount rate 5%", "Vergiye tabi pay %70": "Taxable share 70%", "Vergiye tabi pay %90": "Taxable share 90%",
      "Göreli risklerin fazlası %25 düşük": "Relative risks −25% (excess)", "İkame: meyve suyuna kayma (çapraz esneklik 0,388)": "Substitution: 100% juice (cross-elasticity 0.388)",
      "İkame: azalan hacmin %25'i ayranla yer değiştirir (32 kcal/100 ml; varsayım)": "Substitution: 25% of lost volume → ayran (assumption)",
      "İkame: azalan hacmin %50'i ayranla yer değiştirir (32 kcal/100 ml; varsayım)": "Substitution: 50% of lost volume → ayran (assumption)",
      "Tüketim vekili %20 düşük (vekil tüketim abartılıysa)": "Intake proxy 20% lower",
      "Maliyet: USD × 2025 kuru (T2D 25.473; İKH 238.459/35.312; inme 142.770)": "Costs: USD × 2025 exchange rate", "Maliyet: 2026 TL çalışmaları (İKH 40.297; inme 18.547)": "Costs: 2026 TL studies",
      "Başlangıç obezite: TÜİK 2025 beyana dayalı (%21,8)": "Baseline obesity: TÜİK self-report (21.8%)", "Esneklik: yüksek kaliteli (−1,39)": "Elasticity −1.39 (high quality)",
      "Esneklik: Escobar 2013 (−1,30)": "Elasticity −1.30 (Cabrera Escobar 2013)", "Esneklik: Brezilya yoksul (−1,03)": "Elasticity −1.03 (Brazil, poor)",
      "Esneklik: Brezilya yoksul olmayan (−0,63)": "Elasticity −0.63 (Brazil, non-poor)", "Esneklik: muhafazakâr (−0,67)": "Elasticity −0.67 (conservative; sampled)",
      "Esneklik: tüketim verisi (−3,78; anlamlı değil)": "Elasticity −3.78 (consumption data; n.s.)",
      "Risk gecikmesi: BKİ değişimi hastalık riskine 2 yıl sonra yansır": "Risk lag: BMI effect on disease risk delayed 2 y", "Risk gecikmesi: BKİ değişimi hastalık riskine 5 yıl sonra yansır": "Risk lag: BMI effect on disease risk delayed 5 y", "Yansıma: yüksek kaliteli (0,79)": "Pass-through 0.79 (high quality)"}
a2 = alt[alt.Grup != "Temel"].copy()
a2["lab"] = [EN.get(v, "Pass-through (Türkiye DiD, pooled)" if v.startswith("Yansıma: Türkiye") else v) for v in a2["Varsayım"]]
a2 = a2.sort_values("m")
fig, ax = plt.subplots(figsize=(9.5, 6.6))
ax.barh(a2.lab, a2.m / 1e3, color=["#c8553d" if m < base else "#0f6b5e" for m in a2.m]); ax.axvline(base / 1e3, color="k", ls="--", lw=1)
ax.text(base / 1e3, len(a2) - 0.2, f" Main analysis: {base / 1e3:,.0f}k", fontsize=9, va="bottom")
for i, (m, lo, hi) in enumerate(zip(a2.m, a2.lo, a2.hi)): ax.plot([lo / 1e3, hi / 1e3], [i, i], color="#333", lw=1)
ax.set_xlabel("Lifetime HALYs gained, thousands (line = 95% interval)\nGreen: ≥ main analysis · Red: below main analysis"); ax.set_title("20% tax: sensitivity of lifetime HALYs to each assumption", fontsize=10.5); ax.margins(y=0.06)
save(fig, "e_sens.png")

op = pd.read_csv(D / "op74_karsilastirma.csv")
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.8))
ob = pd.read_csv(D / "baslangic_obezite.csv"); ob_m, ob_f = ob.erkek_pct.tolist(), ob.kadin_pct.tolist()
ax[0].bar([0, 1, 2], ob_m, color=["#0f6b5e", "#7bb7a8", "#e0a458"], width=0.5); ax[0].bar([3.3, 4.3, 5.3], ob_f, color=["#0f6b5e", "#7bb7a8", "#e0a458"], width=0.5)
for xx, v in zip([0, 1, 2, 3.3, 4.3, 5.3], ob_m + ob_f): ax[0].text(xx, v + 0.8, f"{v:.1f}%", ha="center", fontsize=9)
ax[0].set_xticks([1, 4.3]); ax[0].set_xticklabels(["Men", "Women"]); ax[0].set_ylabel("Obesity (%)"); ax[0].set_title("Baseline obesity: which data?")
ax[0].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in ["#0f6b5e", "#7bb7a8", "#e0a458"]], labels=["Model (TBSA, 2025 population)", "TBSA 2017 (measured)", "TÜİK 2025 (self-report)"], frameon=False, fontsize=8, loc="upper left")
lab, mod, ref = [], [], []
for _, r in op.iterrows():
    lab.append(f"{r.Senaryo}\n{'Men' if r.Cinsiyet == 'Erkek' else 'Women'}"); mod.append(parse(r["Model (başlangıçta 35+)"])[0] / 1e3); ref.append(parse(r["OP74 2031"])[0] / 1e3)
xx = np.arange(len(lab)); ax[1].bar(xx - 0.2, mod, 0.4, label="This model (aged 35+ at baseline, year 20)", color="#0f6b5e"); ax[1].bar(xx + 0.2, ref, 0.4, label="OP74 (2016), 2011–2031", color="#b0b8c4")
for i, (m, r_) in enumerate(zip(mod, ref)): ax[1].text(i - 0.2, m + 0.8, f"{m:.1f}", ha="center", fontsize=8); ax[1].text(i + 0.2, r_ + 0.8, f"{r_:.1f}", ha="center", fontsize=8)
ax[1].set_xticks(xx); ax[1].set_xticklabels(lab, fontsize=9); ax[1].set_ylabel("Fewer people with obesity (thousands)"); ax[1].set_title("Comparison with the earlier Turkish estimate (20 years)", fontsize=10); ax[1].legend(frameon=False, fontsize=8)
save(fig, "e_base_op74.png")

ex = pd.read_csv(D / "ornek_hesap_330ml.csv").set_index("senaryo")
fig, ax = plt.subplots(figsize=(6.5, 3.4)); vals = [("S1 10% tax", ex.loc["S1", "enerji_kcal_gun"], ex.loc["S1", "kilo_kg"]), ("S2 20% tax", ex.loc["S2", "enerji_kcal_gun"], ex.loc["S2", "kilo_kg"])]
ax.barh([v[0] for v in vals], [v[2] for v in vals], color=[COL["S1"], COL["S2"]], height=0.5)
for i, v in enumerate(vals): ax.text(v[2] - 0.03, i, f"{v[2]:.2f} kg\n({v[1]:.1f} kcal/day)", va="center", ha="right", fontsize=9)
ax.set_xlim(-2.1, 0.1); ax.set_xlabel("Long-run body-weight change (kg)"); ax.set_title("Adult drinking one 330 ml can per day")
save(fig, "e_kutu.png")

PX = pd.read_csv(D / "coicop_fiyat_endeksleri.csv", index_col=0); pt = pd.read_csv(D / "yansima_analizi.csv"); MONTHS = list(PX.index)
fig, ax = plt.subplots(1, 2, figsize=(13, 4))
b_ = lambda s_: s_ - s_.loc["2017-01":"2017-12"].mean()
for lab, ser, col in [("Soft drinks (COICOP 01260) − water (01250)", PX.mesrubat - PX.su, "#c8553d"), ("Fruit juice (01210) − water (01250)", PX.meyve_suyu - PX.su, "#0f6b5e"), ("Soft drinks (01260) − packaged food", PX.mesrubat - PX.paketli_gida, "#5c7aea")]:
    ax[0].plot(range(len(MONTHS)), b_(ser).values, label=lab, color=col)
ticks = [i for i, m in enumerate(MONTHS) if m.endswith("-01")]
ax[0].set_xticks(ticks); ax[0].set_xticklabels([MONTHS[i][:4] for i in ticks]); ax[0].axhline(0, color="k", lw=.5)
ax[0].axvline(MONTHS.index("2018-02"), color="grey", ls="--", lw=1); ax[0].axvline(MONTHS.index("2020-04"), color="grey", ls=":", lw=1)
ax[0].text(MONTHS.index("2018-02") + 1, -0.098, "2018: 10% excise\n(non-cola, juices)", fontsize=8); ax[0].text(MONTHS.index("2020-04") + 1, -0.098, "2020: cola excise\n25% → 35%", fontsize=8)
ax[0].set_title("Relative log price vs control (2017 mean = 0)"); ax[0].legend(fontsize=8, loc="upper left")
en = ["Pooled (main): water + packaged-food controls", "Pooled, cola share 0.40", "Pooled, cola share 0.70", "Pooled, unit trends", "Controls: water only", "Controls: packaged food only", "Controls: water + food + CPI", "2018 event only", "2020 event only"]
ax[1].errorbar(pt["β (yansıma)"], range(len(pt)), xerr=[pt["β (yansıma)"] - pt["alt (%95)"], pt["üst (%95)"] - pt["β (yansıma)"]], fmt="o", color="#0f6b5e", capsize=3)
ax[1].axvline(1, color="k", lw=.6, ls="--"); ax[1].axvline(0.822, color="#c8553d", lw=1, ls=":"); ax[1].axvline(0, color="grey", lw=.6)
ax[1].set_yticks(range(len(pt))); ax[1].set_yticklabels(en, fontsize=8); ax[1].invert_yaxis(); ax[1].set_xlabel("pass-through (1 = full; dotted red = literature 0.822)"); ax[1].set_title("Estimated pass-through (95% block-bootstrap interval)")
save(fig, "e_passthrough.png")

cons_ = pd.read_csv(D / "muhafazakar_esneklik_sonuclari.csv")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8)); w = 0.38
hal_main = [get("Yaşam boyu", s, "Kazanılan HALY (iskontolu)") for s in SCS]; hal_cons = [parse(v) for v in cons_["HALY (yaşam boyu)"]]
net_main = [get("Yaşam boyu", s, "Net maliyet tasarrufu (milyar TL, iskontolu)") for s in SCS]; net_cons = [parse(v) for v in cons_["Net maliyet tasarrufu (milyar TL)"]]
for a, (m1, m2, sc_, t, yl) in zip(ax, [(hal_main, hal_cons, 1e3, "HALYs gained (lifetime)", "thousands"), (net_main, net_cons, 1, "Net health-care cost saving (lifetime)", "billion TL")]):
    for j, (vals, lab, c) in enumerate([(m1, "Main elasticity −1.59", COL["S2"]), (m2, "Conservative elasticity −0.67", "#c8553d")]):
        mm = np.array([v[0] for v in vals]) / sc_; lo = np.array([v[1] for v in vals]) / sc_; hi = np.array([v[2] for v in vals]) / sc_
        a.bar(np.arange(4) + (j - .5) * w, mm, w, color=c, label=lab, yerr=[mm - lo, hi - mm], capsize=3)
    a.set_xticks(range(4)); a.set_xticklabels([LAB[s] for s in SCS], fontsize=8); a.set_title(t); a.set_ylabel(yl); a.axhline(0, color="k", lw=.6)
ax[0].legend(frameon=False, fontsize=8)
save(fig, "e_cons.png")
print(sorted(p.name for p in OUT.glob("e_*.png")))
