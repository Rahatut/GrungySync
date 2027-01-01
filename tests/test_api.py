import os, tempfile
# TEST_DATABASE_URL only: never reuse DATABASE_URL, these tests drop every table
os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL") or f"sqlite:///{tempfile.mkdtemp()}/t.db"
import pytest
from fastapi.testclient import TestClient
from app.core.db import Base, engine
from app.main import app

c = TestClient(app)
TEXT = "Shot a whole roll today"

@pytest.fixture(autouse=True)
def fresh():
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)

def user(name):
    r = c.post("/api/signup", json={"username": name, "password": "password123"})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}

def call(h, path, body=None):
    return c.post("/api" + path, json=body or {}, headers=h)

def get(h, path):
    return c.get("/api" + path, headers=h).json()

def space(h):
    return call(h, "/spaces", {"name": "Film"}).json()

def post(h, sid, body=TEXT):
    return call(h, "/posts", {"space_id": sid, "body": body})

def test_auth():
    a = user("ann")
    assert get(a, "/me")["username"] == "ann"
    assert call({}, "/signup", {"username": "ANN", "password": "password123"}).status_code == 409
    assert call({}, "/login", {"username": "ann", "password": "wrongpass1"}).status_code == 401
    assert c.get("/api/feed").status_code in (401, 403)

def test_outsider_is_blocked():
    a, b = user("ann"), user("bob")
    s = space(a); pid = post(a, s["id"]).json()["id"]
    assert get(b, "/feed") == []
    assert post(b, s["id"]).status_code == 403
    assert call(b, f"/posts/{pid}/like").status_code == 403
    assert call(b, f"/posts/{pid}/comments", {"body": "hello"}).status_code == 403
    assert c.get(f"/api/spaces/{s['id']}/leaderboard", headers=b).status_code == 403
    assert call(b, "/spaces/join", {"code": "nope"}).status_code == 404
    assert call(b, "/spaces/join", {"code": s["code"]}).status_code == 200
    assert call(b, "/spaces/join", {"code": s["code"]}).status_code == 200
    assert len(get(b, "/feed")) == 1

def test_points_caps_and_no_farming():
    a, b = user("ann"), user("bob")
    s = space(a); call(b, "/spaces/join", {"code": s["code"]})
    ids = [post(a, s["id"]).json()["id"] for _ in range(5)]
    assert get(a, "/me")["points"] == 35          # 3 x 10 + daily 5
    for _ in range(3):                             # like, unlike, like
        call(b, f"/posts/{ids[0]}/like")
    assert get(a, "/me")["points"] == 37
    for _ in range(3):
        call(b, f"/posts/{ids[0]}/comments", {"body": "nice"})
    assert get(b, "/me")["points"] == 8            # comment 3 + daily 5
    assert [r["username"] for r in get(a, f"/spaces/{s['id']}/leaderboard")] == ["ann", "bob"]

def test_follow_and_ranking():
    a, b, d = user("ann"), user("bob"), user("dee")
    s = space(a)
    for h in (b, d): call(h, "/spaces/join", {"code": s["code"]})
    post(b, s["id"]); post(d, s["id"])
    bob = get(b, "/me")["id"]
    assert call(a, f"/users/{bob}/follow").json() == {"following": True}
    assert get(a, "/feed")[0]["author"] == "bob"
    assert call(a, f"/users/{get(a, '/me')['id']}/follow").status_code == 400

def test_blank_input_rejected():
    a = user("ann")
    assert call(a, "/spaces", {"name": "    "}).status_code == 422
    s = space(a)
    assert post(a, s["id"], " " * 20).status_code == 422
    pid = post(a, s["id"]).json()["id"]
    assert call(a, f"/posts/{pid}/comments", {"body": "    "}).status_code == 422

def test_static():
    for p in ("/", "/js/app.js", "/styles/tokens.css"):
        assert c.get(p).status_code == 200

@pytest.mark.skipif(engine.dialect.name != "postgresql", reason="needs Postgres")
def test_parallel_requests():
    from concurrent.futures import ThreadPoolExecutor
    def burst(f):
        with ThreadPoolExecutor(12) as p:
            return {r.status_code for r in p.map(lambda _: f(), range(12))}
    assert burst(lambda: call({}, "/signup", {"username": "same", "password": "password123"})) <= {200, 409}
    a = user("ann"); s = space(a)
    assert burst(lambda: post(a, s["id"])) == {200}
    assert get(a, "/me")["points"] == 35
    pid = get(a, "/feed")[0]["id"]
    assert burst(lambda: call(a, f"/posts/{pid}/like")) <= {200, 409}
