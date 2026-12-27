"""Local twin of the asset server for work in progress: the same viewer page, models straight from the build folders.
serve.py <port>   /assets/dow4-factions/<race>/ = out/surface, /assets/dow4-factions/<race>-remake/ = out/remake/*/"""
import glob, http.server, json, os, sys, urllib.parse
WS = os.environ.get("DOW4_WS") or os.path.expanduser("~/workspace")


def path(p):
    a = [x for x in p.split("/") if x and x != ".."]
    if a[:1] == ["viewer"]:
        return os.path.join(WS, "asset-server", *a)
    if a[:2] == ["assets", "dow4-factions"] and len(a) == 4:
        r, f = a[2], a[3]
        return f"{WS}/dow4-{r[:-7]}/out/remake/{f[:-4]}/{f}" if r.endswith("-remake") else f"{WS}/dow4-{r}/out/surface/{f}"


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p):
        return path(urllib.parse.unquote(urllib.parse.urlparse(p).path)) or "/nonexistent"

    def do_GET(self):
        p = urllib.parse.unquote(urllib.parse.urlparse(self.path).path).strip("/")
        if not p.startswith("api/ls/"):
            return super().do_GET()
        r = p.split("/")[-1]
        d = f"{WS}/dow4-{r[:-7]}/out/remake/*/*.glb" if r.endswith("-remake") else f"{WS}/dow4-{r}/out/surface/*.glb"
        b = json.dumps([{"name": os.path.basename(f), "type": "file", "size": os.path.getsize(f)} for f in sorted(glob.glob(d))]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
