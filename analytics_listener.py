"""
analytics_listener.py
---------------------
Lightweight HTTP Webhook Listener that receives live LinkedIn post metrics from Make.com
and updates the Reinforcement Learning database automatically.

Endpoint: POST http://localhost:8000/analytics
Payload:
    {
        "draft_id": 87,
        "likes": 25,
        "comments": 6,
        "shares": 2,
        "impressions": 850
    }
"""

import os
import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

import db_utils
import analytics_agent


class AnalyticsWebhookHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path == '/analytics':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                data = json.loads(body.decode('utf-8'))
                draft_id = int(data.get("draft_id", 0))
                likes = int(data.get("likes", 0))
                comments = int(data.get("comments", 0))
                shares = int(data.get("shares", 0))
                impressions = int(data.get("impressions", 0))
                
                if draft_id > 0:
                    reward = analytics_agent.record_metrics(draft_id, likes, comments, shares, impressions)
                    
                    response_payload = {
                        "status": "success",
                        "draft_id": draft_id,
                        "reward_score": reward
                    }
                    self._send_response(200, response_payload)
                else:
                    self._send_response(400, {"status": "error", "message": "Missing draft_id"})
            except Exception as e:
                self._send_response(500, {"status": "error", "message": str(e)})
        else:
            self._send_response(404, {"status": "not_found"})

    def do_GET(self):
        if self.path == '/health':
            self._send_response(200, {"status": "healthy", "service": "Advaita Analytics Sync Listener"})
        else:
            self._send_response(404, {"status": "not_found"})

    def _send_response(self, status_code: int, data: dict):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))


def run_server(port: int = 8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, AnalyticsWebhookHandler)
    print("======================================================")
    print(f" 📊 ADVAITA AUTOMATED LINKEDIN ANALYTICS LISTENER")
    print(f" Listening for Make.com webhook stats at http://localhost:{port}/analytics")
    print("======================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Analytics Listener...")
        httpd.server_close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run_server(port)
