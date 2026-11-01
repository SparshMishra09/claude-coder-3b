import http.server
import urllib.request
import json

class Handler(http.server.BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()
        
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_POST(self):
        content_len = int(self.headers.get('Content-Length', 0))
        post_body = self.rfile.read(content_len)
        try:
            data = json.loads(post_body.decode('utf-8'))
            with open("claude_exact_request.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            print("Captured Claude POST request to claude_exact_request.json")
        except Exception as e:
            print("Error parsing json:", e)
        
        req = urllib.request.Request(
            f"http://127.0.0.1:11434{self.path}",
            data=post_body,
            headers={k: v for k, v in self.headers.items() if k.lower() != 'host'}
        )
        try:
            with urllib.request.urlopen(req) as res:
                self.send_response(res.status)
                for k, v in res.getheaders():
                    self.send_header(k, v)
                self.end_headers()
                while True:
                    chunk = res.read(1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    self.wfile.flush()
        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            self.end_headers()
            self.wfile.write(e.read())

server = http.server.ThreadingHTTPServer(('127.0.0.1', 11435), Handler)
print("Listening on 11435...")
server.serve_forever()
