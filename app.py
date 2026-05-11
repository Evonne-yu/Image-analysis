"""Runnable web application for vehicle inspection AI audit assistance."""
from __future__ import annotations

from http import HTTPStatus
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import argparse
import csv
import io
import json
import mimetypes
import os

from analyzer import InspectionRecord, VehicleAuditAnalyzer
from database import list_reports, save_report

ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
DB_PATH = Path(os.environ.get("AUDIT_DB", ROOT / "data" / "audit.sqlite3"))
ANALYZER = VehicleAuditAnalyzer()


def parse_csv(text: str) -> list[InspectionRecord]:
    reader = csv.DictReader(io.StringIO(text))
    return [InspectionRecord.from_mapping(row) for row in reader]


class AuditHandler(BaseHTTPRequestHandler):
    server_version = "VehicleAudit/1.0"

    def do_GET(self) -> None:  # noqa: N802 - stdlib hook
        path = urlparse(self.path).path
        if path == "/api/health":
            self.send_json({"status": "ok", "service": "vehicle-inspection-ai-audit"})
            return
        if path == "/api/requirements":
            self.send_json(self.requirements_payload())
            return
        if path == "/api/reports":
            query = parse_qs(urlparse(self.path).query)
            limit = int(query.get("limit", ["100"])[0])
            self.send_json({"items": list_reports(DB_PATH, limit=limit)})
            return
        self.serve_static(path)

    def do_POST(self) -> None:  # noqa: N802 - stdlib hook
        path = urlparse(self.path).path
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length)
        if path == "/api/audit":
            payload = json.loads(body.decode("utf-8") or "{}")
            record = InspectionRecord.from_mapping(payload)
            result = ANALYZER.analyze(record).to_dict()
            report_id = save_report(DB_PATH, result)
            result["id"] = report_id
            self.send_json(result, status=HTTPStatus.CREATED)
            return
        if path == "/api/audit/csv":
            records = parse_csv(body.decode("utf-8-sig"))
            results = []
            for record in records:
                result = ANALYZER.analyze(record).to_dict()
                result["id"] = save_report(DB_PATH, result)
                results.append(result)
            self.send_json({"items": results}, status=HTTPStatus.CREATED)
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Unknown endpoint")

    def serve_static(self, path: str) -> None:
        if path in ("", "/"):
            path = "/index.html"
        requested = (STATIC_DIR / path.lstrip("/")).resolve()
        if not str(requested).startswith(str(STATIC_DIR.resolve())) or not requested.exists() or requested.is_dir():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        content_type = mimetypes.guess_type(str(requested))[0] or "application/octet-stream"
        data = requested.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload: dict[str, object], status: HTTPStatus = HTTPStatus.OK) -> None:
        data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    @staticmethod
    def requirements_payload() -> dict[str, object]:
        return {
            "title": "監理檢驗動態影像 AI 辨識與稽核自動化輔助系統",
            "agency": "交通部公路局高雄市區監理所",
            "functional_requirements": [
                "自動匯入監理檢驗資料",
                "車牌辨識準確度目標 90% 以上",
                "車輛廠牌、車體樣式、顏色、大燈、煞車燈、方向燈等查核準確度目標 70% 以上",
                "AI 智慧查核異常警告與查核結果介面",
                "支援同一車輛 2 筆以上驗車紀錄的覆驗與整合",
                "產生含截圖/影片連結與四至六鏡頭資訊的清單式報表",
            ],
            "non_functional_requirements": [
                "8 小時代檢廠影像需於 2 小時內完成稽核並產出報表",
                "稽核結果報表保存 1 年以上並提供歷史查詢",
                "規劃使用者與資訊人員教育訓練",
                "資料傳輸加密、簽署保密切結、驗收後 2 週內銷毀影像資料",
            ],
        }


def run(host: str, port: int) -> None:
    server = ThreadingHTTPServer((host, port), AuditHandler)
    print(f"Vehicle inspection audit app running on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Vehicle inspection AI audit assistant")
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    args = parser.parse_args()
    run(args.host, args.port)
