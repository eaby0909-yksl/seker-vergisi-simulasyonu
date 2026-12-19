"""Tüm hattı sırayla çalıştırır: defter → şekiller → rapor → Table S9 CSV'si.

Kullanım (depo kökünden):
    python src/run_all.py            # N_MC=2000
    N_MC=200 python src/run_all.py   # hızlı deneme
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent


def run(*cmd):
    print("→", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=SRC)


def main():
    run(sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
        "--ExecutePreprocessor.timeout=3000", "seker_vergisi_model.ipynb")
    run(sys.executable, "export_figures.py")
    run(sys.executable, "charts.py")
    run(sys.executable, "table_s9.py")
    run(sys.executable, "build_report.py")


if __name__ == "__main__":
    main()
