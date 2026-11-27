"""
Compiles KRMU_DAA_CAPSTONE_ASSIGNMENT.html into Mini_Courier_Planner_Capstone_Report.pdf.
"""

import os
import sys
import subprocess
import fitz

def main():
    html_file = os.path.abspath("KRMU_DAA_CAPSTONE_ASSIGNMENT.html")
    pdf_file = os.path.abspath("Mini_Courier_Planner_Capstone_Report.pdf")

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    print(f"--> Compiling KRMU 12-page Report using Chrome: {pdf_file}")
    cmd = [
        chrome_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_file}",
        html_file,
    ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(pdf_file):
        doc = fitz.open(pdf_file)
        print(f"--> SUCCESS! Generated PDF Report: {pdf_file}")
        print(f"    Page count: {len(doc)} pages | Size: {os.path.getsize(pdf_file)/1024:.1f} KB")

        # Check total pages and adjust counter if needed
        total_p = len(doc)
        print(f"--> Total pages: {total_p}")
    else:
        print("--> Error compiling PDF:", res.stderr)

if __name__ == "__main__":
    main()
