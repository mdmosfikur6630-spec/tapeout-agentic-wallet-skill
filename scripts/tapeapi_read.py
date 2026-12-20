#!/usr/bin/env python3
"""Free signed TapeAPI reads (no signup, no key). Stdlib only.
Usage: tapeapi_read.py [method] [--params '{"address":"0x..."}']
Methods: blockNumber, bnbUsd, balance, tokenInfo, tokenBalance (priceBEM 0).
Prints the signed response envelope as JSON. Never signs or sends value."""
import argparse, json, sys, urllib.request, uuid
BASE = "https://api.tapeapi.fun/tapeapi/v1/"
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("method", nargs="?", default="bnbUsd")
    ap.add_argument("--params", default="{}", help="JSON params object")
    a = ap.parse_args()
    body = json.dumps({"id": uuid.uuid4().hex, "method": a.method,
                       "params": json.loads(a.params)}).encode()
    req = urllib.request.Request(BASE + a.method, data=body,
        headers={"Content-Type": "application/json", "User-Agent": "tapeout-skill"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(json.dumps(json.load(r), indent=2))
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)})); sys.exit(1)
if __name__ == "__main__":
    main()
