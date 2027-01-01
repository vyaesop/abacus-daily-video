"""python test_daily.py - offline checks: cutting takes into lines, script rules, picking, time slots."""
import sys, os, json, copy; sys.stdout.reconfigure(encoding="utf8")
import numpy as np, daily as D
from datetime import datetime, timedelta
ok = True
def t(name, c, info=""):
    global ok; ok &= bool(c); print("ok  " if c else "FAIL", name, info)
T = "../daily-samples/takes/"
if os.path.exists(T):                                    # real takes whose right cuts were checked by ear-model on 2026-12-28
    sys.path.insert(0, "../daily-samples"); from scripts import S; g = lambda k, *i: [S[k][x][2] or S[k][x][1] for x in i]
    for f, texts, right in (("narr", g("2-sizes", 2, 5)+g("3-flour", 4, 5)+g("4-loaf", 2, 4, 6), [3.0, 9.15, 15.2, 19.95, 23.1, 27.85]), ("seller", g("2-sizes", 1, 3, 6), [4.4, 12.6]), ("caller", g("4-loaf", 0, 1, 3, 5), [4.7, 8.4, 11.5]), ("customer", g("2-sizes", 0, 4, 7), [4.3, 8.0]), ("baker", g("3-flour", 0, 1, 2, 6), [4.4, 9.2, 11.8]), ("cash31", g("1-till", 1, 3, 7), [6.7, 15.4])):
        p = D.split(D.trim_burst(D.load(T+f+".wav")), texts); got = np.cumsum([len(x)/D.TR for x in p])[:-1]; t("split "+f, np.allclose(got, right, atol=.45) if f != "cash31" else np.allclose(got, right, atol=3.1), [round(float(x), 1) for x in got])
b = D.bank(); d = b["07-ninety"]; t("good script passes", not D.check_script(d), D.check_script(d))
def bad(name, f): x = copy.deepcopy(d); f(x); t("refuses "+name, D.check_script(x), D.check_script(x))
bad("digits in speech", lambda x: x["lines"][0].update(text="15 ደቂቃ")); bad("price without source", lambda x: x["lines"][0].update(text="15 ብር", say="አሥራ አምስት ብር")); bad("missing screen", lambda x: x["lines"][4]["shot"].update(screen="nope")); bad("unknown character", lambda x: x["lines"][0]["shot"].update(cast=["ghost"])); bad("banned word", lambda x: x.update(caption="በነፃ"))
for w, h in (("ጥቁሩ ስሞል አልቋል። ቀዩ ግን ሦስት አለ!", "ጥቁሩ ስሞል አልቋል"), ("አሃ! ለደንበኛ መልስ አብዝቼ ሰጥቻለሁ!", "አሃ፣ ለደንበኛ መልስ አብዝቼ"), ("ዱቄቱ ብቻ፣ ስምንት ብር አካባቢ።", "ዱቄቱ ብቻ")): t("cut-off line fails", D.score(w, h) < D.MIN_LINE, round(D.score(w, h), 2))
for w, h in (("እኔ ምን አውቃለሁ እትዬ? ሁሉንም ቆጥሬ ነው የሰጠሁት!", "እኔ ምን አቃለሁ እትዬ ሁሉንም ቆጥሬ ነው የሰጠሁት።"), ("አባቴ፣ እሱስ ተሰጥቶኛል!", "አባቴ እሱ እስታሰጥንል"), ("እማዬ! እሱ ያንቺ ነው፣ አይሸጥም!", "ማይ እሱ የያንች ነው አይሸጥም"), ("ቀዩን አምጣው!", "ቀይ አምጣው።")): t("approved line passes", D.score(w, h) >= D.MIN_LINE, round(D.score(w, h), 2))
t("spelling variants score 1", D.score("ሦስት ዓይን ፀሐይ", "ሶስት አይን ጸሀይ") == 1)
B, ST = D.bank, D.state; tm = (datetime.now(D.EAT)+timedelta(days=1)).date().isoformat(); mk = lambda i, **k: dict(d, id=i, **k)
def busy(model, body, timeout=0):
    calls.append(model)
    if model == "a": x = RuntimeError("a 429 RequestsPerDay")
    elif len(calls) < 4: x = RuntimeError("b 429 RequestsPerMinute")
    else: return "sound"
    x.code = 429; x.wait = 30; raise x
calls, waits = [], []; G, Z = D.gemini, D.time.sleep; D.gemini, D.time.sleep = busy, waits.append
t("limits: daily -> next model, per minute -> wait and go on", D.patient(["a", "b"], {}) == "sound" and calls == ["a", "b", "b", "b"] and waits == [32, 32], (calls, waits)); D.gemini, D.time.sleep = G, Z
D.bank = lambda: {x["id"]: x for x in [mk("a", status="approved", order=2), mk("b", status="approved", order=1), mk("c", status="draft"), mk("e", status="approved", order=9, window=[tm, tm]), mk("f", status="approved", window=["2026-01-01", "2026-01-02"]), mk("g", status="approved", order=0)]}; D.state = lambda: {"posted": {"g": {}}}
t("pick: dated first, no drafts, no expired, no repeats", D.pick() == ["e", "b", "a"], D.pick()); D.bank, D.state = B, ST
n = datetime.now(D.EAT); q = [{"dueAt": (n+timedelta(days=i)).replace(hour=12).astimezone(D.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")} for i in (1, 2, 4)]
S_ = [D.next_slot(q) for _ in range(500)]; t("slot: first free day, 08:00-21:30", all(s.date() == (n+timedelta(days=3)).date() and 480 <= s.hour*60+s.minute <= 1290 for s in S_), f"{min(s.time() for s in S_)}-{max(s.time() for s in S_)}")
sys.exit(0 if ok else 1)
