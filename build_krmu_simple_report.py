"""
build_krmu_simple_report.py
Loads KRMU_DAA_CAPSTONE_ASSIGNMENT.html, injects Base64 image assets,
and compiles it into Mini_Courier_Planner_Capstone_Report.pdf using headless Chrome.
"""

import os
import sys
import base64
import subprocess
import fitz

def get_base64_img(rel_path):
    abs_path = os.path.abspath(rel_path)
    if os.path.exists(abs_path):
        with open(abs_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
            return f"data:image/png;base64,{encoded}"
    return ""

def main():
    template_path = os.path.abspath("KRMU_DAA_CAPSTONE_ASSIGNMENT.html")
    with open(template_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Inject Base64 assets
    banner_b64 = get_base64_img("krmu_banner_clean.png")
    sorting_chart_b64 = get_base64_img("reports/charts/sorting_comparison.png")
    knapsack_chart_b64 = get_base64_img("reports/charts/knapsack_scaling.png")
    routing_chart_b64 = get_base64_img("reports/charts/routing_performance.png")
    route_map_b64 = get_base64_img("reports/charts/route_map_visualization.png")

    content = content.replace("__BANNER_B64__", banner_b64)
    content = content.replace("__SORTING_CHART_B64__", sorting_chart_b64)
    content = content.replace("__KNAPSACK_CHART_B64__", knapsack_chart_b64)
    content = content.replace("__ROUTING_CHART_B64__", routing_chart_b64)
    content = content.replace("__ROUTE_MAP_B64__", route_map_b64)

    compiled_html_path = os.path.abspath("KRMU_COMPILED_FOR_PRINT.html")
    with open(compiled_html_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"--> Saved compiled HTML to: {compiled_html_path}")

    pdf_file = os.path.abspath("Mini_Courier_Planner_Capstone_Report.pdf")

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    print(f"--> Compiling to PDF using headless Chrome: {chrome_path}")
    cmd = [
        chrome_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_file}",
        compiled_html_path,
    ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(pdf_file):
        doc = fitz.open(pdf_file)
        print(f"--> [SUCCESS] Generated PDF Report: {pdf_file}")
        print(f"    Total Page count: {len(doc)} pages | Size: {os.path.getsize(pdf_file)/1024:.1f} KB")

        # Check each page
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=100)
            img_path = f"page_preview_{i+1}.png"
            pix.save(img_path)
        print(f"--> Rendered previews for all {len(doc)} pages.")
        return len(doc)
    else:
        print("--> Error compiling PDF:", res.stderr)
        return -1

if __name__ == "__main__":
    main()
