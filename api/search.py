from http.server import BaseHTTPRequestHandler
import json
import urllib.request
import urllib.parse
import re

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        if not post_data:
            self.send_error_resp("リクエストデータがありません。")
            return
            
        try:
            body = json.loads(post_data.decode('utf-8'))
        except json.JSONDecodeError:
            self.send_error_resp("無効なJSON形式です。")
            return
            
        query = body.get('query', '')

        if not query:
            self.send_error_resp("検索ワードを入力してください。")
            return

        encoded_query = query.encode('shift_jis', errors='ignore')
        data = urllib.parse.urlencode({'kana_ait': encoded_query, 'start_file_no': 0}).encode('ascii')
        req = urllib.request.Request("http://www.jah.ne.jp/~kako/cgi-bin/dwm_kana_search.cgi/~kako/", data=data)
        
        try:
            html = urllib.request.urlopen(req).read().decode('shift_jis', errors='ignore')
            
            links = re.findall(r'href="([^"]*/ox/dwm/se/[^"]*\.html)"', html)
            if not links:
                if "URL=" in html:
                    m = re.search(r'URL=([^"]*/ox/dwm/se/[^"]*\.html)', html)
                    if m:
                        links = [m.group(1)]
            
            if not links:
                self.send_success_resp({"success": False, "message": f"「{query}」の検索結果が見つかりませんでした。"})
                return
                
            first_link = links[0]
            if first_link.startswith("../"):
                first_link = first_link.replace("../../ox/dwm", "http://www.interq.or.jp/ox/dwm")
            
            req_page = urllib.request.Request(first_link, headers={'User-Agent': 'Mozilla/5.0'})
            page_html = urllib.request.urlopen(req_page).read().decode('shift_jis', errors='replace')
            
            page_html = re.sub(r'<head>.*?</head>', '', page_html, flags=re.DOTALL|re.IGNORECASE)
            page_html = re.sub(r'<script.*?>.*?</script>', '', page_html, flags=re.DOTALL|re.IGNORECASE)
            page_html = re.sub(r'<style.*?>.*?</style>', '', page_html, flags=re.DOTALL|re.IGNORECASE)
            
            text = re.sub(r'<[^>]+>', ' ', page_html)
            text = re.sub(r'\s+', ' ', text)
            text = text.strip()
            
            # The client-side will do the prompt summarization, or we can just send the full text
            # and let the frontend format it with LLM? Or just show the raw text?
            # Actually, to make this truly useful like the agent, the backend should just return the raw text,
            # and the frontend can either format it natively or present it nicely.
            self.send_success_resp({"success": True, "url": first_link, "text": text})

        except Exception as e:
            self.send_success_resp({"success": False, "message": str(e)})

    def do_OPTIONS(self):
        # Handle CORS preflight
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def send_error_resp(self, msg):
        self.send_response(400)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({"success": False, "message": msg}).encode('utf-8'))

    def send_success_resp(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
