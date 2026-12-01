"""
api/index.py - Vercel Python Serverless Function Entrypoint
Routes all web overview, interactive dashboard, and API requests through
DashboardRequestHandler with zero extra runtime dependencies.
"""

import os
import sys
from urllib.parse import parse_qs, urlencode, urlparse

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.web_dashboard import DashboardRequestHandler


def resolve_vercel_path(raw_path: str) -> str:
    """Normalizes Vercel rewrite query (`__route`) back into the original request path."""
    parsed = urlparse(raw_path)
    if parsed.path in ("/api/index", "/api/index.py"):
        qs = parse_qs(parsed.query, keep_blank_values=True)
        route_vals = qs.pop("__route", None)
        target = route_vals[0] if route_vals else "/"
        if not target.startswith("/"):
            target = "/" + target
        if qs:
            return f"{target}?{urlencode(qs, doseq=True)}"
        return target
    return raw_path


class handler(DashboardRequestHandler):
    """Vercel Python runtime handler delegating to DashboardRequestHandler."""

    def do_GET(self) -> None:
        self.path = resolve_vercel_path(self.path)
        super().do_GET()

    def do_POST(self) -> None:
        self.path = resolve_vercel_path(self.path)
        super().do_POST()
