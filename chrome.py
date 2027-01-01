"""One headless Chrome page over the DevTools protocol (Windows and Linux)."""
import base64, json, os, shutil, subprocess, tempfile, time, urllib.request
import websocket
CHROME = os.environ.get("CHROME") or next((p for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe", shutil.which("google-chrome"), shutil.which("chromium")] if p and os.path.exists(p)), None)

class Page:
    """One headless Chrome, one page, over CDP."""
    def __init__(self, port, width, height, scale):
        self.port = port; self.dir = tempfile.mkdtemp(prefix="cdp-"); self.id = 0
        self.proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--run-all-compositor-stages-before-draw", "--disable-low-res-tiling", "--disable-checker-imaging", "--hide-scrollbars", "--no-first-run", "--disable-extensions", "--mute-audio", "--no-sandbox",
                                      "--allow-file-access-from-files", "--remote-allow-origins=*", f"--remote-debugging-port={port}", f"--user-data-dir={self.dir}", f"--window-size={width},{height}", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(200):
            try:
                targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json")); pages = [t for t in targets if t["type"] == "page"]
                if pages: break
            except Exception: pass
            time.sleep(0.1)
        else: raise RuntimeError("chrome did not expose a page")
        try:
            self.ws = websocket.create_connection(pages[0]["webSocketDebuggerUrl"], max_size=None, timeout=120, suppress_origin=True)
        except Exception:
            self.proc.kill(); self.proc.wait(); shutil.rmtree(self.dir, ignore_errors=True); raise
        self.call("Page.enable"); self.call("Runtime.enable")
        self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=scale, mobile=False)

    def call(self, method, **params):
        self.id += 1; mid = self.id
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg: raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def eval(self, expr, await_promise=False):
        r = self.call("Runtime.evaluate", expression=expr, awaitPromise=await_promise, returnByValue=True)
        if "exceptionDetails" in r: raise RuntimeError(r["exceptionDetails"].get("text", "") + " " + json.dumps(r["exceptionDetails"].get("exception", {}))[:300])
        return r.get("result", {}).get("value")

    def open(self, url):
        self.call("Page.navigate", url=url)
        for _ in range(600):
            try:
                if self.eval("typeof window.__ready !== 'undefined'"): break
            except Exception: pass
            time.sleep(0.05)
        self.eval("window.__ready.then(()=>true)", await_promise=True)

    def seek_shot(self, t):
        self.eval(f"window.__seek({t}).then(()=>true)", await_promise=True)
        return base64.b64decode(self.call("Page.captureScreenshot", format="jpeg", quality=95)["data"])

    def close(self):
        try: self.ws.close()
        except Exception: pass
        self.proc.kill(); self.proc.wait()
        shutil.rmtree(self.dir, ignore_errors=True)
