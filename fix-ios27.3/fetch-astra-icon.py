import base64
import json
import os
import subprocess
import sys
import urllib.request

MEGA_FILE_ID = "QAQClZrb"
MEGA_KEY = "3uYsKF6hNSIKdmRe55bwQMdNJfybEd4wYFLbIpOsphs"


def main():
    out = sys.argv[1]
    request = urllib.request.Request(
        "https://g.api.mega.co.nz/cs?id=0",
        data=json.dumps([{"a": "g", "p": MEGA_FILE_ID, "g": 1}]).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    info = json.loads(urllib.request.urlopen(request, timeout=60).read().decode("utf-8"))[0]
    url = info["g"].replace("http://", "https://")
    enc_path = "/tmp/astra-icon.enc"
    urllib.request.urlretrieve(url, enc_path)

    key = base64.urlsafe_b64decode(MEGA_KEY + "=")
    raw_key = bytes(a ^ b for a, b in zip(key[:16], key[16:32]))
    iv = key[16:24] + b"\x00" * 8
    tmp_out = out + ".tmp"
    subprocess.check_call([
        "openssl", "enc", "-d", "-aes-128-ctr",
        "-K", raw_key.hex(), "-iv", iv.hex(),
        "-in", enc_path, "-out", tmp_out,
    ])
    with open(tmp_out, "rb") as handle:
        head = handle.read(8)
    if head != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("Astra icon download did not decrypt to a PNG")
    os.replace(tmp_out, out)
    print("Astra icon downloaded:", out)


if __name__ == "__main__":
    main()
