"""Make the next Abacus video and schedule it on TikTok. See README.md.
  python daily.py                 next approved script -> video -> Buffer, tomorrow at a random hour
  python daily.py --make ID       only make out/ID.mp4 (nothing is uploaded or scheduled)
  python daily.py --list          the script bank and what is left
  python daily.py --stills ID 1,5 a contact sheet at those seconds
Nothing is ever posted unless the script is "approved" and every check passes."""
import sys, os, re, json, time, wave, base64, random, hashlib, difflib, shutil, subprocess, threading, uuid, itertools, glob
import urllib.request, urllib.error, concurrent.futures as cf
from datetime import datetime, timedelta, timezone
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
SR, TR = 48000, 24000; EAT = timezone(timedelta(hours=3)); CHANNEL = "abacus.et"; FIRST, LAST = 8*60, 21*60+30
VOICE_MODELS = ["gemini-3.1-flash-tts-preview", "gemini-3.8-flash-tts"]; EARS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]
VOICES = {"narr": "Charon", "owner": "Kore", "cashier": "Puck", "customer": "Leda", "seller": "Fenrir", "baker": "Kore", "husband": "Fenrir",
          "caller": "Puck", "elder": "Algenib", "shopkeeper": "Leda", "mother": "Gacrux", "son": "Puck"}
SIGN = {"who": "narr", "text": "አባከስ፤ ንግድዎ በእጅዎ።", "shot": {"kind": "end"}}
MIN_LINE, MIN_ALL, MAX_RATE = .68, .80, 11.5     # user-approved lines score .75-1.0 and run at 3-10 syllables/s

def secret(name):
    """Environment first (GitHub secrets), then the git-ignored local.py on the owner's laptop."""
    if os.environ.get(name): return os.environ[name].strip()
    try: from local import find; v = find(name)
    except ImportError: v = None
    return v or sys.exit(f"missing secret {name}")

# ---------------------------------------------------------------- scripts
def bank(): return {d["id"]: d for d in (json.load(open(p, encoding="utf8")) for p in sorted(glob.glob("bank/*.json")))}
def state(): return json.load(open("state.json", encoding="utf8")) if os.path.exists("state.json") else {"posted": {}}
def check_script(d):
    """Mistakes that must never reach a render."""
    bad = []; chars = re.search(r"const P=\{(.*?)\n const|const P=\{([\s\S]*?)\};", open("stage.js", encoding="utf8").read())[0]
    for i, l in enumerate(d["lines"]):
        s = l["shot"]; say = l.get("say") or l["text"]; w = f"{d['id']} line {i}: "
        if l["who"] != "crowd" and l["who"] not in VOICES: bad.append(w+"unknown speaker")
        if re.search(r"[0-9A-Za-z]", say): bad.append(w+"digits or Latin letters in the spoken text")
        for who in s.get("cast", []):
            if f"{who}:{{" not in chars: bad.append(w+"unknown character "+who)
        if s["kind"] == "phone" and not os.path.exists(f"assets/screens/{s['screen']}.jpg"): bad.append(w+"missing screen")
        if s["kind"] not in ("cast", "phone", "proverb", "ledger", "card", "dead", "tg", "chat"): bad.append(w+"unknown shot "+s["kind"])
        if s["kind"] == "tg" and re.search(r"ብር", " ".join(s["foot"])) and not d.get("sources"): bad.append(w+"a price without a source")
        for ph in (s.get("photo"), s.get("hold", {}).get("photo")):
            if ph and not os.path.exists(f"assets/photos/{ph}.jpg"): bad.append(w+"missing photo")
    if re.search(r"\d+\s*ብር|ብር\s*\d+", " ".join(l["text"] for l in d["lines"])) and not d.get("sources"): bad.append(d["id"]+": a price without a source")
    if re.search("ባጌት|በነፃ|ብቸኛው|የመጀመሪያው", " ".join(l["text"] for l in d["lines"])+d["caption"]): bad.append(d["id"]+": banned wording")
    if d["bg"] != "shelf" and not os.path.exists(f"assets/photos/{d['bg']}_bg.jpg"): bad.append(d["id"]+": missing background")
    return bad
def pick():
    """Next approved, unused script; dated ones (holidays) first while their window is open."""
    day = (datetime.now(EAT)+timedelta(days=1)).date().isoformat(); done = state()["posted"]; c = []
    for d in bank().values():
        if d["status"] != "approved" or d["id"] in done: continue
        a, b = d.get("window", ["", "9"]); 
        if a <= day <= b: c.append((0 if "window" in d else 1, d.get("order", 99), d["id"]))
    return [x[2] for x in sorted(c)]

# ---------------------------------------------------------------- voices
def gemini(model, body, timeout=60):
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", json.dumps(body).encode(), {"x-goog-api-key": secret("GEMINI_API_KEY"), "Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(r, timeout=timeout))["candidates"][0]["content"]["parts"]
    except urllib.error.HTTPError as e:
        b = e.read().decode(errors="replace"); q = " ".join(sorted(set(re.findall(r'"quotaId":\s*"([^"]+)"', b)))); w = re.search(r'"retryDelay":\s*"([\d.]+)s', b)
        x = RuntimeError(f"{model} {e.code} {q or ' '.join(b[:200].split())}"); x.code = e.code; x.wait = float(w[1]) if w else 0; raise x
    except (OSError, KeyError, IndexError) as e: raise RuntimeError(f"{model} {type(e).__name__}")
def patient(models, body, timeout=60):
    """Limits per minute are waited out, and do not cost a retake. A model whose daily limit is used up is replaced by the next one."""
    for m in models:
        for n in range(7):
            try: return gemini(m, body, timeout)
            except RuntimeError as e:
                last = e; c = getattr(e, "code", 0)
                if "PerDay" in str(e) or c in (400, 401, 403, 404): break
                time.sleep(min(70, max(getattr(e, "wait", 0)+2, 10*(n+1))) if c == 429 else 8*(n+1))
    raise last
def save(p, a):
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(TR); w.writeframes(np.asarray(a).astype("<i2").tobytes())
def load(p): return np.frombuffer(wave.open(p).readframes(10**9), "<i2")
def trim_burst(a):
    """Drop the hissy burst Gemini sometimes adds at the very end. Never cuts at a pause (that used to eat words)."""
    w = TR//100; n = len(a)//w; f = a[:n*w].reshape(n, w).astype(np.float32); rms = np.sqrt((f**2).mean(1)); hiss = np.sqrt((np.diff(f, axis=1)**2).mean(1)); i = n
    while i > 0 and n-i < 60 and (rms[i-1] == 0 or (rms[i-1] >= 2000 and hiss[i-1] >= .6*rms[i-1])): i -= 1
    while i < n and rms[i] == 0: i += 1
    return a[:i*w] if n-i >= 3 else a
FOLD = {a: b for A, B in (("ሐሑሒሓሔሕሖ", "ሀሁሂሀሄህሆ"), ("ኀኁኂኃኄኅኆ", "ሀሁሂሀሄህሆ"), ("ሃ", "ሀ"), ("ኻ", "ሀ"), ("ሠሡሢሣሤሥሦ", "ሰሱሲሳሴስሶ"), ("ዐዑዒዓዔዕዖ", "አኡኢአኤእኦ"), ("ኣ", "አ"), ("ጸጹጺጻጼጽጾ", "ፀፁፂፃፄፅፆ")) for a, b in zip(A, B)}
norm = lambda s: re.sub(r"[^ሀ-ፚ]", "", "".join(FOLD.get(c, c) for c in s))
def score(want, got):
    """0-1. A transcript much shorter than the script means words were cut off: that fails however well the rest matches."""
    a, b = norm(want), norm(got); r = difflib.SequenceMatcher(None, a, b).ratio(); return r if len(b) >= .74*len(a) else min(r, .5)
def split(a, texts):
    """Cut one take into its lines: of all ways to group the spoken bits, the one whose lengths fit the texts and whose cuts fall in long pauses."""
    w = TR//100; r = np.sqrt((a[:len(a)//w*w].reshape(-1, w).astype(np.float32)**2).mean(1)); seg = []
    for x in np.where(r > 260)[0]:
        if seg and x-seg[-1][1] <= 12: seg[-1][1] = x
        else: seg.append([x, x])
    seg = [(s, e+1) for s, e in seg if e-s > 4]; k, m = len(texts), len(seg)
    if m < k: return None
    syl = np.array([len(norm(t)) for t in texts], float); talk = np.array([e-s for s, e in seg], float); want = syl/syl.sum()*talk.sum()
    gap = [seg[i+1][0]-seg[i][1] for i in range(m-1)]; cum = np.concatenate([[0], talk.cumsum()]); INF = 1e9
    cost = np.full((k+1, m+1), INF); back = np.zeros((k+1, m+1), int); cost[0][0] = 0
    for i in range(1, k+1):
        for j in range(i, m+1):
            for p in range(i-1, j):
                if cost[i-1][p] >= INF: continue
                c = cost[i-1][p]+abs(np.log((cum[j]-cum[p])/want[i-1]))*1.0-(min(gap[j-1], 150)/100 if j < m else 0)
                if c < cost[i][j]: cost[i][j] = c; back[i][j] = p
    ends = [m]
    for i in range(k, 1, -1): ends.append(back[i][ends[-1]])
    ends = ends[::-1]; cuts = [0]+[(seg[e-1][1]+seg[e][0])//2*w for e in ends[:-1]]+[len(a)]
    return [a[x:y] for x, y in zip(cuts, cuts[1:])]
def hear(wav):
    b = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(open(wav, "rb").read()).decode()}}, {"text": "Transcribe this Amharic audio exactly as spoken, in Ethiopic script, numbers as words. Do not correct or complete anything. Output only the transcript."}]}], "generationConfig": {"temperature": 0}}
    out = []
    for m in EARS:
        for n in range(4):
            try: out.append("".join(x.get("text", "") for x in gemini(m, b, 40))); break
            except RuntimeError as e:
                if "PerDay" in str(e): break
                time.sleep(9)
    return out
def judge(wav, text):
    """(score, syllables per second) - blind transcription against the script. None = nobody could listen."""
    h = hear(wav); a = load(wav).astype(np.float32); w = TR//100; talk = (np.sqrt((a[:len(a)//w*w].reshape(-1, w)**2).mean(1)) > 260).sum()/100
    return (max(score(text, x) for x in h) if h else None), len(norm(text))/max(talk, .1), h
def voices(d):
    """One take per speaker (that is what keeps the accent steady), checked line by line; up to 3 takes."""
    D = f"work/{d['id']}"; os.makedirs(D, exist_ok=True); by = {}
    for i, l in enumerate(d["lines"]):
        if l["who"] != "crowd": by.setdefault(l["who"], []).append((i, l.get("say") or l["text"]))
    def one(who):
        todo = [(i, t) for i, t in by[who] if not os.path.exists(f"{D}/{i:02d}.wav")]; best = {}; notes = []
        for take in range(4):
            if not todo: break
            # The model sometimes drops the first line of a take, so a retake starts with another one; the last try is one line alone.
            rest = []
            if take: todo = todo[1:]+todo[:1]
            if take == 3: todo, rest = todo[:1], todo[1:]
            models = VOICE_MODELS[::-1] if take == 2 else VOICE_MODELS; raw = f"{D}/take-{who}-{take}.wav"
            try:
                if not os.path.exists(raw):
                    p = patient(models, {"contents": [{"role": "user", "parts": [{"text": "\n\n[long pause]\n\n".join(t for _, t in todo)}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": d.get("voices", {}).get(who, VOICES[who])}}}}}, 90)
                    save(raw, np.frombuffer(base64.b64decode(p[0]["inlineData"]["data"]), "<i2"))
            except RuntimeError as e: notes.append(str(e)[:160]); todo += rest; continue
            parts = split(trim_burst(load(raw)), [t for _, t in todo])
            if not parts: notes.append(f"take {take}: fewer phrases than lines"); todo += rest; continue
            for (i, t), a in zip(list(todo), parts):
                p = f"{D}/try-{i:02d}-{take}.wav"; save(p, a); s, rate, h = judge(p, t)
                if s is None: raise RuntimeError("no model could listen to the recording")
                best[i] = max(best.get(i, (0, "")), (s-(1 if rate > MAX_RATE else 0), p)); print(f"  {who} line {i} take {take}: {s:.2f}, {rate:.1f} syl/s"+("" if s >= MIN_LINE else f"  heard: {h[0][:60]!r}"))
            todo = [(i, t) for i, t in todo if best[i][0] < MIN_LINE]+rest
        if todo: raise RuntimeError(f"{who}: lines {[i for i, _ in todo]} never passed. {notes}")
        for i, (_, p) in best.items(): shutil.copy(p, f"{D}/{i:02d}.wav")
        return [b[0] for b in best.values()]
    with cf.ThreadPoolExecutor(3) as ex: sc = [x for r in ex.map(one, by) for x in r]
    if sc and np.mean(sc) < MIN_ALL: raise RuntimeError(f"voices average {np.mean(sc):.2f}")

# ---------------------------------------------------------------- sound + timeline
def rd(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def tidy(p):
    a = rd(p); n = SR//100; on = np.where(np.sqrt((a[:len(a)//n*n].reshape(-1, n)**2).mean(1)) > .008)[0]
    a = a[max(0, on[0]*n-n*5):on[-1]*n+n*14]; act = a[np.abs(a) > .02]; return a*(.13/np.sqrt((act**2).mean()))
def bell():
    o = np.zeros(int(SR*1.25), np.float32)
    for s in (0, .17, .34):
        t = np.arange(int(SR*.8))/SR; b = sum(g*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f, g, q in ((1480, 1, 5), (2230, .6, 7), (3420, .45, 9), (4700, .25, 13)))*(1-np.exp(-t*900)); i = int(s*SR); o[i:i+len(b)] += b
    return o/np.abs(o).max()*.55
def crowd():
    b0 = tidy("assets/voice/amen.wav"); vs = [np.interp(np.arange(0, len(b0), q), np.arange(len(b0)), b0) for q in (1.32, 1.12, .95)]; a = np.zeros(SR*3, np.float32)
    for j in range(9):
        v = vs[j % 3]; v = np.interp(np.arange(0, len(v), [1, .94, 1.07][j//3]), np.arange(len(v)), v); o = int(SR*.018*j); a[o:o+len(v)] += v[:len(a)-o]*.3
    return a[:max(map(len, vs))+SR//6]
def build(d):
    k = d["id"]; L = d["lines"]+[SIGN]; t = .95 if d.get("bell") else .25; lines = []; buf = np.zeros(SR*80, np.float32); fx = buf.copy()
    if d.get("bell"): b = bell(); fx[int(.05*SR):int(.05*SR)+len(b)] = b
    for i, l in enumerate(L):
        sh = l["shot"]; a = crowd() if l["who"] == "crowd" else tidy("assets/voice/sign.wav" if sh["kind"] == "end" else f"work/{k}/{i:02d}.wav")
        s = int(t*SR); buf[s:s+len(a)] += a; e = t+len(a)/SR; n = SR//30; env = np.sqrt((np.pad(a, (0, -len(a) % n)).reshape(-1, n)**2).mean(1)); env = np.convolve(np.clip(env/.2, 0, 1)**.7, [.25, .5, .25], "same")
        lines.append(dict(who=l["who"], text=l["text"], a=round(t, 3), b=round(e, 3), shot=round(t-.12 if i else 0, 3), env=[round(float(x), 2) for x in env], s=sh)); t = e+d.get("gap", .5)+(.18 if sh["kind"] == "phone" else 0)
    dur = round(t+1.5, 2); N = int(dur*SR); m = rd(f"assets/music/light-{d['music']}.mp3"); m = np.tile(m, 2)[:N]; m = m/np.sqrt((m**2).mean())*.1
    w = SR//10; g = np.convolve((np.abs(buf[:N]) > .02).astype(np.float32)[::w], np.ones(5)/5, "same"); g = np.interp(np.arange(N), np.arange(len(g))*w, np.clip(g*2, 0, 1))
    mix = np.tanh(buf[:N]*1.25)+fx[:N]+m*(1-.72*g); mix[-SR//2:] *= np.linspace(1, 0, SR//2); mix *= .89/np.abs(mix).max()
    with wave.open(f"work/{k}/raw.wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype("<i2").tobytes())
    af = ("acompressor=threshold=-20dB:ratio=3:attack=4:release=90:makeup=4," if d.get("loud") else "")+f"loudnorm=I={-11.5 if d.get('loud') else -15}:TP=-1:LRA=9"
    os.makedirs("build", exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"work/{k}/raw.wav", "-af", af, "-ar", str(SR), "-ac", "2", f"work/{k}/mix.wav"], check=True)
    c = json.load(open("assets/photos/credits.json", encoding="utf8")).get(d["bg"]); credit = f"ፎቶ፦ {c['creator']} ({'CC0' if c['license'] == 'cc0' else 'CC BY '+c['license_version']})" if c else ""
    open(f"build/{k}.js", "w", encoding="utf8").write("window.D="+json.dumps(dict(id=k, bg=d["bg"], prop=d.get("prop", "table"), dur=dur, credit=credit, lines=lines), ensure_ascii=False)); return dur

# ---------------------------------------------------------------- picture
PORT = itertools.count(random.randint(10000, 20000))
def page(k):
    from chrome import Page
    p = Page(next(PORT), 1080, 1920, 1); p.open("file:///"+os.path.abspath("stage.html").replace("\\", "/").lstrip("/")+"?id="+k); return p
def render(k, dur, workers):
    N = int(dur*30); fr = f"work/{k}/frames"; shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr); todo = [range(a, min(a+90, N)) for a in range(0, N, 90)]; lock = threading.Lock(); errs = []
    def work():
        while True:
            with lock:
                if not todo: return
                c = todo.pop(0)
            for _ in range(4):
                try:
                    p = page(k)
                    try:
                        for f in c:
                            o = f"{fr}/{f:05d}.jpg"
                            if os.path.exists(o): continue
                            p.eval(f"window.__seek({f/30}).then(()=>true)", await_promise=True); b = base64.b64decode(p.call("Page.captureScreenshot", format="jpeg", quality=93, optimizeForSpeed=True)["data"])
                            open(o+".t", "wb").write(b); os.replace(o+".t", o)
                    finally: p.close()
                    break
                except Exception as e: errs.append(str(e)[:100])
    th = [threading.Thread(target=work) for _ in range(workers)]; [x.start() for x in th]; [x.join() for x in th]
    miss = [f for f in range(N) if not os.path.exists(f"{fr}/{f:05d}.jpg")]
    if miss: raise RuntimeError(f"{len(miss)} frames missing {errs[:2]}")
    os.makedirs("out", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{fr}/%05d.jpg", "-i", f"work/{k}/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-vf", "scale=out_range=tv,format=yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", f"out/{k}.mp4"], check=True); shutil.rmtree(fr)
def verify(d, dur):
    """The finished file, not the parts: size, length, black frames, loudness, and every line still audible."""
    f = f"out/{d['id']}.mp4"; p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height", "-of", "json", f], capture_output=True, check=True).stdout)
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", f, "-vf", "blackdetect=d=0.2", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf8", errors="ignore").stderr; lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); bad = []
    v = next(s for s in p["streams"] if "width" in s)
    if (v["width"], v["height"], v["codec_name"]) != (1080, 1920, "h264") or len(p["streams"]) != 2: bad.append("format")
    if abs(float(p["format"]["duration"])-dur) > .5 or not 12 < dur < 60: bad.append(f"length {dur}")
    if "black_start" in r: bad.append("black frames")
    if not -18 < lufs < -10: bad.append(f"loudness {lufs}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", "24000", f"work/{d['id']}/final.wav"], check=True); h = hear(f"work/{d['id']}/final.wav"); all_ = " ".join(l.get("say") or l["text"] for l in d["lines"]); s = max((score(all_, x) for x in h), default=0)
    if s < .7: bad.append(f"final sound matches the script only {s:.2f}")
    print(f"  final: {dur}s, {lufs} LUFS, words {s:.2f}"); 
    if bad: raise RuntimeError("final check: "+", ".join(bad))
def make(d, workers):
    bad = check_script(d)
    if bad: raise RuntimeError("; ".join(bad))
    t = time.time(); voices(d); dur = build(d); print(f"  voices and sound ready ({time.time()-t:.0f}s), {dur}s long"); render(d["id"], dur, workers); print(f"  rendered ({time.time()-t:.0f}s)"); verify(d, dur)

# ---------------------------------------------------------------- posting
def buffer(q, v=None):
    r = urllib.request.Request("https://api.buffer.com", json.dumps({"query": q, "variables": v or {}}).encode(), {"Authorization": "Bearer "+secret("BUFFER_API_KEY"), "Content-Type": "application/json", "User-Agent": "video-scheduler"})
    try: b = json.load(urllib.request.urlopen(r, timeout=40))
    except urllib.error.HTTPError as e: raise RuntimeError(f"Buffer {e.code} {e.read()[:200]!r}")
    if b.get("errors"): raise RuntimeError("Buffer "+json.dumps(b["errors"])[:300])
    return b["data"]
def channel():
    for o in buffer("query{account{organizations{id}}}")["account"]["organizations"]:
        for c in buffer("query($i:OrganizationId!){channels(input:{organizationId:$i}){id name service isDisconnected isLocked}}", {"i": o["id"]})["channels"]:
            if c["service"].lower() == "tiktok" and c["name"] == CHANNEL and not c["isDisconnected"] and not c["isLocked"]: return o["id"], c["id"]
    raise RuntimeError(f"TikTok {CHANNEL} is not connected in Buffer")     # by name: the account also holds zentanee and addisherald
def queue(org, ch):
    n = [e["node"] for e in buffer("query($i:PostsInput!){posts(first:50,input:$i){edges{node{id status dueAt text}}}}", {"i": {"organizationId": org, "filter": {"status": ["scheduled"], "channelIds": [ch]}}})["posts"]["edges"]]
    return n
def next_slot(posts):
    """The first day from tomorrow with nothing scheduled, at a random time between 08:00 and 21:30 Addis."""
    used = {datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00")).astimezone(EAT).date() for p in posts if p["dueAt"]}; day = datetime.now(EAT).date()+timedelta(days=1)
    while day in used: day += timedelta(days=1)
    return datetime(day.year, day.month, day.day, tzinfo=EAT)+timedelta(minutes=random.randint(FIRST, LAST))
def upload(k):
    key, sec, cloud = re.match(r"cloudinary://([^:]+):([^@]+)@(.+)", secret("CLOUDINARY_URL")).groups(); p = {"folder": "abacus-videos", "overwrite": "true", "public_id": k, "timestamp": str(int(time.time()))}
    p["signature"] = hashlib.sha1(("&".join(f"{a}={p[a]}" for a in sorted(p))+sec).encode()).hexdigest(); p["api_key"] = key; B = uuid.uuid4().hex
    b = b"".join(f'--{B}\r\nContent-Disposition: form-data; name="{a}"\r\n\r\n{x}\r\n'.encode() for a, x in p.items())+f'--{B}\r\nContent-Disposition: form-data; name="file"; filename="{k}.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode()+open(f"out/{k}.mp4", "rb").read()+f"\r\n--{B}--\r\n".encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.cloudinary.com/v1_1/{cloud}/video/upload", b, {"Content-Type": "multipart/form-data; boundary="+B}), timeout=180))["secure_url"]
def main():
    a = sys.argv[1:]; W = int(os.environ.get("WORKERS", max(2, (os.cpu_count() or 4)//2)))
    if "--list" in a:
        done = state()["posted"]
        for d in bank().values(): print(f"{d['status']:9} {'posted '+done[d['id']]['due'][:16] if d['id'] in done else '':24} {d['id']:22} {d['title']}", *check_script(d), sep="  ")
        print(len(pick()), "approved and waiting"); return
    if "--stills" in a:
        import io; from PIL import Image
        k, ts = a[a.index("--stills")+1:][:2]; build(bank()[k]); p = page(k); im = [Image.open(io.BytesIO(p.seek_shot(float(t)))).resize((360, 640)) for t in ts.split(",")]; p.close(); c = min(6, len(im)); S = Image.new("RGB", (c*366, -(-len(im)//c)*646))
        for i, x in enumerate(im): S.paste(x, (i % c*366, i//c*646))
        S.save(f"work/{k}/stills.jpg", quality=88); print(f"work/{k}/stills.jpg"); return
    if "--make" in a: d = bank()[a[a.index("--make")+1]]; make(d, W); print("made", f"out/{d['id']}.mp4"); return
    ids = pick()
    if not ids: sys.exit("The script bank is empty: approve new scripts.")      # a failed run = an email from GitHub
    org, ch = channel(); q = queue(org, ch)
    if len(q) >= 9: print("Buffer already holds", len(q), "posts; nothing to do"); return
    last = None
    for k in ids[:2]:                                                          # one spare if the first can't pass its checks
        d = bank()[k]; print(k, d["title"])
        if any(p["text"] == d["caption"] for p in q): raise RuntimeError(f"{k} is already in Buffer's queue but not in state.json")
        try: make(d, W)
        except RuntimeError as e: last = e; print("  FAILED", e); continue
        due = next_slot(q); r = buffer("mutation($i:CreatePostInput!){createPost(input:$i){... on PostActionSuccess{post{id status}} ... on MutationError{message}}}", {"i": {"channelId": ch, "text": d["caption"], "assets": [{"video": {"url": upload(k), "metadata": {"thumbnailOffset": 1200}}}], "schedulingType": "automatic", "mode": "customScheduled", "dueAt": due.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")}})["createPost"]
        if not r.get("post"): raise RuntimeError(f"Buffer refused: {r.get('message')}")
        s = state(); s["posted"][k] = {"due": due.isoformat(), "buffer": r["post"]["id"]}; json.dump(s, open("state.json", "w", encoding="utf8"), indent=1); print(f"  scheduled {due:%a %d %b %H:%M}; {len(ids)-1} approved scripts left"); return
    sys.exit(f"no video today: {last}")
if __name__ == "__main__": main()
