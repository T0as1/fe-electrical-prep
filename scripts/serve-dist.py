# Serves the web export the way GitHub Pages will, for checking locally: python3 scripts/serve-dist.py, then open http://localhost:8787/fe-electrical-prep/
# Serves dist/ at /fe-electrical-prep like GitHub Pages: missing paths get 404.html with status 404,
# and /dir resolves to /dir.html or /dir/index.html.
import http.server, os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else "dist"; PREFIX = "/fe-electrical-prep"
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if not path.startswith(PREFIX):
            return self.send_error(404)
        rel = path[len(PREFIX):].lstrip("/")
        cands = [rel, rel + ".html", os.path.join(rel, "index.html")] if rel else ["index.html"]
        for c in cands:
            full = os.path.join(ROOT, c)
            if os.path.isfile(full):
                return self.serve(full, 200)
        return self.serve(os.path.join(ROOT, "404.html"), 404)
    def serve(self, full, status):
        self.send_response(status)
        ctype = self.guess_type(full)
        self.send_header("Content-Type", ctype)
        with open(full, "rb") as f: data = f.read()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8787), H).serve_forever()
