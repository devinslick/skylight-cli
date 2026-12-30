#!/usr/bin/env python3
"""Verify a skylight-cli GitHub release end to end.

For every asset: download by API url (the repo's UA — the WAF fingerprints
clients), re-hash, compare against GitHub's per-asset `digest` AND the
published .sha256 sidecar, and check the binary header magic (ELF/Mach-O/PE).
Usage: verify_release_assets.py [vX.Y.Z]   (default: v0.4.3)
"""
import hashlib
import json
import subprocess
import sys
import urllib.request

VER = sys.argv[1] if len(sys.argv) > 1 else "v0.4.3"
REPO = "skylight-community/skylight-cli"
UA = "skylight-cli/" + VER.lstrip("v")
MACOS_MAGIC = (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xcf\xfa\xed\xdd")


def gh(path):
    return json.loads(subprocess.run(["gh", "api", path], capture_output=True, text=True).stdout)


def fetch(a):
    return urllib.request.urlopen(
        urllib.request.Request(a["url"], headers={"Accept": "application/octet-stream", "User-Agent": UA}),
        timeout=120).read()


rel = gh(f"repos/{REPO}/releases/tags/{VER}")
assets = {a["name"]: a for a in rel["assets"]}
ok = True
for name, a in sorted(assets.items()):
    data = fetch(a)
    digest = a.get("digest", "")
    sha = hashlib.sha256(data).hexdigest()
    line = f"{name:34s} {len(data):9d} bytes"
    if digest.startswith("sha256:") and sha != digest.split(":", 1)[1]:
        print(line + "  API DIGEST MISMATCH")
        ok = False
        continue
    if name.endswith(".sha256"):
        print(line + "  sidecar")
        continue
    head = data[:4]
    kind = "ELF" if head.startswith(b"\x7fELF") else "PE" if head.startswith(b"MZ") else (
        "Mach-O" if any(head.startswith(m) for m in MACOS_MAGIC) else "UNKNOWN")
    line += f"  header={kind:6s}"
    side = name + ".sha256"
    if side in assets:
        want = fetch(assets[side]).decode().split()[0]
        if want != sha:
            line += "  SIDECAR MISMATCH"
            ok = False
        else:
            line += "  sidecar OK"
    if kind == "UNKNOWN":
        ok = False
    print(line)

print("ALL ASSETS VERIFIED" if ok else "VERIFICATION FAILED")
sys.exit(0 if ok else 1)
