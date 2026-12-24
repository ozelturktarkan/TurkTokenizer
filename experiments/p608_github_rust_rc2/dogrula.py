"""Herkese açık P608 bağlantılarını kimlik bilgisi kullanmadan doğrula."""
from pathlib import Path
from urllib.request import Request, urlopen
import datetime
import hashlib
import json

HERE = Path(__file__).resolve().parent
REPO = "ozelturktarkan/TurkTokenizer"
TAG = "v0.2.0-rc.2"
BASE = "https://github.com/"+REPO+"/releases/"
ZIP = "TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip"
EXPECTED = {
    ZIP: (31920155, "515e53c8cfda2e364a444ef3fdb5e38390c1360802be6e5c36401d1dbd63d103"),
    ZIP+".sha256": (113, "a823832c92021da0bb906db505129f3f450e73d82d206043b6cdee01e2aae3a9")
}

def check(ok, what):
    if not ok:
        raise ValueError(what)

def main():
    rec = json.loads((HERE/"yayin.json").read_text("utf8"))
    check(rec["prerelease"] and not rec["draft"] and rec["url"]==BASE+"tag/"+TAG, TAG)
    check(sorted(a["name"] for a in rec["assets"]) == sorted(EXPECTED), "Dosyalar")
    verified = {}
    for asset in rec["assets"]:
        name = asset["name"]
        size, expected = EXPECTED[name]
        url = BASE+"download/"+TAG+"/"+name
        check(url == asset["browser_download_url"], "Adres")
        sha = hashlib.sha256()
        count = 0
        with urlopen(Request(url, headers={"User-Agent":"TurkTokenizer-P608-verify"}), timeout=75) as response:
            check(response.status==200 and response.url.startswith("https://"), "İndirme")
            while data := response.read(262144):
                count += len(data)
                check(count<=size, "Boyut")
                sha.update(data)
        check(count == asset["size"] == size and sha.hexdigest() == expected
              and asset["digest"] == "sha256:"+expected, name)
        print(name,count,sha.hexdigest(),flush=True)
        verified[name] = dict(bytes=count, sha256=expected)
    result = dict(id=rec["id"], url=rec["url"], anonymous=True, assets=verified,
                  utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (HERE/"indirme.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")

if __name__ == "__main__":
    main()
