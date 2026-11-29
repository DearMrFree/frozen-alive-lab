#!/usr/bin/env python3
"""Screenshot pages and collect console errors, using headless Chrome over CDP.

  python scripts/check_pages.py ch02-ice lab        # named pages
  python scripts/check_pages.py --all               # every page
Writes PNGs to /tmp/shots and prints any console errors or failed requests.
"""
import argparse
import base64
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SHOTS = "/tmp/shots"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def serve(port):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=SITE, **k)

        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


NOPROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class CDP:
    def __init__(self, port):
        import websocket  # type: ignore
        self.port = port
        last = None
        for _ in range(60):
            try:
                tabs = json.load(NOPROXY.open(f"http://127.0.0.1:{port}/json", timeout=5))
                page = [t for t in tabs if t["type"] == "page"][0]
                self.ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=35,
                                                      http_proxy_host=None, http_proxy_port=None)
                return
            except Exception as e:  # noqa: BLE001
                last = e
                time.sleep(0.3)
        raise RuntimeError(f"chrome did not come up: {last!r}")

    def send(self, method, **params):
        self._id = getattr(self, "_id", 0) + 1
        self.ws.send(json.dumps({"id": self._id, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self._id:
                return msg.get("result", {})
            self.events.append(msg)

    events = []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=1200)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--dark", action="store_true")
    args = ap.parse_args()

    try:
        import websocket  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages",
                        "websocket-client"], check=True)

    pages = args.pages
    if args.all or not pages:
        info = json.load(open(os.path.join(SITE, "build-info.json")))
        pages = info["pages"]

    os.makedirs(SHOTS, exist_ok=True)
    port = free_port()
    serve(port)
    dport = free_port()
    chrome = subprocess.Popen([
        "google-chrome", "--headless=new", f"--remote-debugging-port={dport}",
        "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--remote-allow-origins=*",
        f"--window-size={args.width},{args.height}",
        "--force-color-profile=srgb", "--font-render-hinting=none", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        cdp = CDP(dport)
        cdp.send("Runtime.enable")
        cdp.send("Log.enable")
        cdp.send("Network.enable")
        cdp.send("Page.enable")
        if args.dark:
            cdp.send("Emulation.setEmulatedMedia", media="screen",
                     features=[{"name": "prefers-color-scheme", "value": "dark"}])
        problems = 0
        for slug in pages:
            cdp.events.clear()
            cdp.send("Page.navigate", url=f"http://127.0.0.1:{port}/{slug}.html")
            time.sleep(2.2)
            cdp.send("Runtime.evaluate", expression="1")  # drain
            errs = []
            for ev in cdp.events:
                m = ev.get("method")
                if m == "Log.entryAdded":
                    e = ev["params"]["entry"]
                    if e.get("level") == "error":
                        errs.append(f'{e.get("source")}: {e.get("text")[:180]}')
                elif m == "Runtime.exceptionThrown":
                    d = ev["params"]["exceptionDetails"]
                    errs.append("exception: " + (d.get("exception", {}).get("description", d.get("text", ""))[:180]))
                elif m == "Network.loadingFailed":
                    errs.append("request failed: " + ev["params"].get("errorText", "")[:80])
            if args.full:
                metrics = cdp.send("Page.getLayoutMetrics")
                h = int(metrics["cssContentSize"]["height"])
                cdp.send("Emulation.setDeviceMetricsOverride", width=args.width, height=min(h, 20000),
                         deviceScaleFactor=1, mobile=False)
                time.sleep(0.4)
            shot = cdp.send("Page.captureScreenshot", format="png")
            path = os.path.join(SHOTS, f"{slug}{'-dark' if args.dark else ''}.png")
            with open(path, "wb") as f:
                f.write(base64.b64decode(shot["data"]))
            if args.full:
                cdp.send("Emulation.clearDeviceMetricsOverride")
            flag = "  !! " if errs else "  ok  "
            print(f"{flag}{slug}")
            for e in dict.fromkeys(errs):
                print(f"        {e}")
                problems += 1
        print(f"\n{len(pages)} pages, {problems} problems. Screenshots in {SHOTS}")
    finally:
        chrome.terminate()


if __name__ == "__main__":
    main()
