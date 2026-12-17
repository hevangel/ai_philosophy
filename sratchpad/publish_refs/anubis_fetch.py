"""Fetch a URL behind an Anubis proof-of-work challenge by solving the PoW
(the same hashcash computation the site's own JavaScript performs)."""
import hashlib, json, re, sys, time
import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def solve(challenge: str, difficulty: int) -> int:
    prefix = "0" * difficulty
    n = 0
    while True:
        h = hashlib.sha256((challenge + str(n)).encode()).hexdigest()
        if h.startswith(prefix):
            return n
        n += 1

def fetch(url: str, out: str, base: str = None) -> None:
    s = requests.Session()
    s.headers["User-Agent"] = UA
    r = s.get(url, timeout=60)
    if "anubis_challenge" not in r.text:
        open(out, "wb").write(r.content)
        print("direct", r.status_code, len(r.content), r.headers.get("content-type"))
        return
    m = re.search(r'<script id="anubis_challenge" type="application/json">(.*?)</script>', r.text, re.S)
    data = json.loads(m.group(1))
    ch = data["challenge"]
    diff = ch.get("difficulty", 1)
    origin = base if base else "{0.scheme}://{0.netloc}".format(requests.utils.urlparse(url))
    for field in ("randomData", "id", "challenge"):
        if field not in ch:
            continue
        nonce = solve(ch[field], diff)
        proof = hashlib.sha256((ch[field] + str(nonce)).encode()).hexdigest()
        params = {"id": ch["id"], "response": proof, "nonce": str(nonce),
                  "redir": url, "elapsedTime": "750"}
        pr = s.get(origin + "/.within.website/x/cmd/anubis/api/pass-challenge",
                   params=params, timeout=60)
        print("field", field, "pass-challenge:", pr.status_code)
        if pr.status_code == 200 and "anubis" not in pr.text[:2000].lower():
            r2 = s.get(url, timeout=120)
            print("final:", r2.status_code, len(r2.content), r2.headers.get("content-type"))
            if r2.status_code == 200 and "anubis_challenge" not in r2.text[:4000]:
                open(out, "wb").write(r2.content)
                return
    raise SystemExit("could not pass challenge")

if __name__ == "__main__":
    fetch(sys.argv[1], sys.argv[2])
