"""Run the whole pipeline:  python run_all.py"""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
for script in ["generate_data", "clean_data", "eda", "segmentation", "forecast", "excel_report"]:
    print(f"\n=== {script} ===", flush=True)
    subprocess.run([sys.executable, str(root / "src" / f"{script}.py")], check=True)
print("\nDone. Now start the dashboard:  streamlit run app/dashboard.py")
