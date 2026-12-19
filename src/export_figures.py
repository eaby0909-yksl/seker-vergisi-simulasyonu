"""Çalıştırılmış defterdeki şekilleri report/figures/ altına PNG olarak çıkarır.

Şekiller, üretildikleri hücrenin kodundaki başlık metnine göre adlandırılır.
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "src" / "seker_vergisi_model.ipynb"
OUT = ROOT / "report" / "figures"

NAMES = [
    ("Obesity prevalence (closed cohort", "nb_obezite_zaman.png"),
    ("Tax burden (% of total expenditure", "nb_esitlik_yuk_haly.png"),
    ("cost-effectiveness plane", "nb_tornado_maliyet_etkililik.png"),
    ("{dis} – {meas}", "nb_gbd_egrileri.png"),
    ("permutation importance", "nb_ml_onem.png"),
    ("ML emulator: HALYs gained per 100,000", "nb_ml_haly.png"),
    ("Relative log price vs control", "nb_yansima.png"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    found = set()
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        pngs = [o["data"]["image/png"] for o in cell.get("outputs", []) if "data" in o and "image/png" in o["data"]]
        if not pngs:
            continue
        src = "".join(cell["source"])
        for key, name in NAMES:
            if key in src:
                (OUT / name).write_bytes(base64.b64decode(pngs[0]))
                found.add(name)
                break
    missing = {n for _, n in NAMES} - found
    if missing:
        raise SystemExit(f"Defterde bulunamayan şekiller: {sorted(missing)}")
    print("yazıldı:", sorted(found))


if __name__ == "__main__":
    main()
