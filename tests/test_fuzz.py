"""Chidamlilik: hamma /api va /pub manzillariga buzuq qiymatlar yuboriladi — server hech qachon 5xx (ichki xato) bermasligi shart."""
import json
import re
import unittest
import urllib.error
import urllib.parse
import urllib.request

from tests.harness import WebServer, add_movie, cleanup, init_data, make_app

BAD = ["", "x", "-1", "0", "99999999999999999999", "%00", "1' OR '1'='1", "<script>", "../../etc/passwd", "a" * 3000]
KEYS = ["id", "q", "page", "offset", "limit", "sort", "kind", "code", "ids", "lang"]
BODIES = [b"", b"{", b"[]", b"null", b'{"id":"x"}', b'{"id":-1,"text":"a"}', b'{"ids":"x"}',
          json.dumps({"id": 10 ** 30, "q": "a" * 3000}).encode(), b'{"act":"zzz","name":null}', b'{"ids":[null,{},"a"]}', b"\xff\xfe"]


class Fuzz(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = make_app(admins="1")
        add_movie(cls.app, 101, "Avatar Suv yo'li")
        add_movie(cls.app, 103, "Qasoskorlar", premium=True)
        cls.web = WebServer(cls.app)

    @classmethod
    def tearDownClass(cls):
        cleanup(cls.app)

    def _hit(self, method, path, uid=0, body=None):
        h = {"Content-Type": "application/json"}
        if uid:
            h["X-Init-Data"] = init_data(uid)
        req = urllib.request.Request(self.web.base + path, data=body, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_no_server_errors_on_garbage(self):
        from pathlib import Path
        src = (Path(__file__).resolve().parent.parent / "app" / "webapp.py").read_text(encoding="utf-8")
        routes = sorted(set(re.findall(r'"(/(?:api|pub)/[a-z_/]+)"', src)))
        self.assertGreater(len(routes), 30)
        bad = []
        for uid in (0, 5, 1):                       # mehmon, oddiy foydalanuvchi, admin
            for r in routes:
                for k in KEYS:
                    for v in BAD:
                        st = self._hit("GET", f"{r}?{k}={urllib.parse.quote(v)}", uid)
                        if st >= 500:
                            bad.append(f"GET {r}?{k}={v[:12]!r} uid={uid} -> {st}")
                for body in BODIES:
                    st = self._hit("POST", r, uid, body)
                    if st >= 500:
                        bad.append(f"POST {r} {body[:24]!r} uid={uid} -> {st}")
        self.assertEqual(bad[:10], [], f"{len(bad)} ta ichki xato")


if __name__ == "__main__":
    unittest.main()
