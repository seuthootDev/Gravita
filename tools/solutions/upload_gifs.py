"""해답 GIF를 Cloudinary에 올린다. 프로젝트 폴더에서:
  set CLOUDINARY_URL=cloudinary://<API Key>:<API Secret>@<Cloud name>   (키는 파일에 적지 않는다)
  python tools/solutions/upload_gifs.py [개수]     바뀐 GIF만 올린다(개수를 주면 그만큼만 시험)
다 올리면 build_docs.py의 GIF_BASE 주소에서 v 숫자를 하나 올리고 문서를 다시 만든다."""
import glob
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor

SRC = "exports/solutions"
DONE = SRC + "/uploaded.json"
FOLDER = "gravita"
LIMIT = 5 * 1024 * 1024  # GitHub는 이보다 큰 바깥 그림을 안 보여 준다(404 Content length exceeded)


def upload(path, key, secret, cloud):
    p = {"invalidate": "true", "overwrite": "true", "public_id": FOLDER + "/" + os.path.basename(path)[:-4], "timestamp": str(int(time.time()))}
    sign = hashlib.sha1(("&".join("%s=%s" % kv for kv in sorted(p.items())) + secret).encode()).hexdigest()
    p.update(api_key=key, signature=sign)
    b = uuid.uuid4().hex
    body = b"".join(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, k, v)).encode() for k, v in p.items())
    body += ('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: image/gif\r\n\r\n' % (b, os.path.basename(path))).encode()
    body += open(path, "rb").read() + ("\r\n--%s--\r\n" % b).encode()
    req = urllib.request.Request("https://api.cloudinary.com/v1_1/%s/image/upload" % cloud, body, {"Content-Type": "multipart/form-data; boundary=" + b})
    for wait in (2, 8, None):
        try:
            return json.load(urllib.request.urlopen(req, timeout=120))["bytes"]
        except urllib.error.HTTPError as e:
            if wait is None or e.code < 500 and e.code not in (420, 429):
                raise RuntimeError("%s: %d %s" % (path, e.code, e.read()[:200].decode("utf-8", "replace")))
        except OSError:
            if wait is None:
                raise
        time.sleep(wait)


def main():
    m = re.fullmatch(r"cloudinary://([^:]+):([^@]+)@([\w-]+)", os.environ.get("CLOUDINARY_URL", "").strip())
    if not m:
        sys.exit("CLOUDINARY_URL이 없거나 모양이 다릅니다: cloudinary://<API Key>:<API Secret>@<Cloud name>")
    done = json.load(open(DONE)) if os.path.exists(DONE) else {}
    md5 = {f: hashlib.md5(open(f, "rb").read()).hexdigest() for f in sorted(glob.glob(SRC + "/stage*.gif"))}
    big = [os.path.basename(f) for f in md5 if os.path.getsize(f) > LIMIT]
    if big:
        sys.exit("5MB를 넘는 GIF(GitHub 문서에 안 보임): " + ", ".join(big))
    todo = [f for f in md5 if done.get(os.path.basename(f)) != md5[f]][:int(sys.argv[1]) if len(sys.argv) > 1 else None]
    print("올릴 것 %d개 / 전체 %d개" % (len(todo), len(md5)))
    bad = 0

    def one(f):
        try:
            upload(f, *m.groups())
            return f, None
        except Exception as e:
            return f, e

    with ThreadPoolExecutor(4) as ex:
        for f, err in ex.map(one, todo):
            if err:
                bad += 1
                print("실패", f, err)
            else:
                done[os.path.basename(f)] = md5[f]
                json.dump(done, open(DONE, "w"))
    print("실패 %d개 · GIF_BASE = \"https://res.cloudinary.com/%s/image/upload/%s/\"" % (bad, m[3], FOLDER))
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()
