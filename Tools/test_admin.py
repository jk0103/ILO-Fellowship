"""Offline tests for admin and user accounts. No key, no network, no Firestore.

Firebase's cookie check and every Firestore call the routes make are replaced
with stand-ins, so what runs is the real chain from session cookie to role to
route: current_user(), role_of(), admin_required, and the templates. The
end-to-end version against the real project is in test_app.py.

Run:  python3 Tools/test_admin.py
"""

import _root  # noqa: F401  (the app's modules live one folder up)
import copy
import json
import os

import app as m

checks = []


def check(label, condition):
    checks.append((label, bool(condition)))
    print("%-52s %s" % (label, "PASS" if condition else "FAIL"))


# --- stand-ins ----------------------------------------------------------------

# Which session cookie belongs to whom: the claims Firebase would hand back,
# and the profile Firestore holds.
ACCOUNTS = {
    "cookie-user": (
        {"uid": "u1", "email": "student@example.com", "email_verified": True},
        {"username": "student", "email": "student@example.com", "role": "user"}),
    "cookie-old-user": (   # made before roles existed: no role field at all
        {"uid": "u2", "email": "old@example.com", "email_verified": True},
        {"username": "old", "email": "old@example.com"}),
    "cookie-role-admin": (
        {"uid": "a1", "email": "teacher@example.com", "email_verified": False},
        {"username": "teacher", "email": "teacher@example.com", "role": "admin"}),
    "cookie-env-admin": (
        {"uid": "a2", "email": "Boss@Example.com", "email_verified": True},
        {"username": "boss", "email": "boss@example.com", "role": "user"}),
    "cookie-env-unverified": (   # an email/password sign-up for boss's address
        {"uid": "x1", "email": "boss@example.com", "email_verified": False},
        {"username": "impostor", "email": "boss@example.com", "role": "user"}),
}


def verify_session_cookie(cookie, **_):
    if cookie not in ACCOUNTS:
        raise ValueError("bad cookie")
    return dict(ACCOUNTS[cookie][0])


def get_profile(uid):
    for claims, profile in ACCOUNTS.values():
        if claims["uid"] == uid:
            return dict(copy.deepcopy(profile), uid=uid)
    return None


SEED = json.load(open(os.path.join(m.BASE_DIR, "seed_questions.json")))[0]
made, saved = [], []


def make(count, difficulty, _saved):
    made.append(count)
    return [dict(copy.deepcopy(SEED), difficulty=difficulty or "easy")
            for _ in range(count)]


def save_question(question, created_by=None):
    saved.append(created_by)
    return "q%d" % len(saved)


m.fb_auth.verify_session_cookie = verify_session_cookie
m.store.ensure_app = lambda: None
m.store.get_profile = get_profile
m.store.pool_take = lambda **_: []
m.store.pool_add = lambda questions, **_: list(questions)
m.store.pool_counts = lambda **_: {"total": 0}
m.store.list_questions = lambda **_: []
m.store.list_pool = lambda **_: []
m.store.question_counts = lambda **_: {}
m.store.save_question = save_question
m.store.progress_counts = lambda uid: {}
profile_edits = []
m.store.update_profile = lambda uid, **fields: (
    profile_edits.append(fields) or get_profile(uid))
m.CHAPTERS[5]["make"] = make
m.app.config.update(TESTING=True)
os.environ["ADMIN_EMAILS"] = " someone@else.org,  boss@example.com "


def client(cookie=None):
    c = m.app.test_client()
    if cookie:
        c.set_cookie("__session", cookie, domain="localhost")
    return c


def generate(c):
    return c.post("/api/questions/generate",
                  json={"chapter": 5, "difficulty": "easy", "count": 1})


# --- role_of ------------------------------------------------------------------

role = m.role_of
check("a profile with role admin is an admin",
      role({"role": "admin"}, {}) == "admin")
check("a profile with role user is a user", role({"role": "user"}, {}) == "user")
check("a profile with no role is a user", role({}, {}) == "user")
check("ADMIN_EMAILS with a verified email is an admin",
      role({"role": "user"},
           {"email": "BOSS@example.com", "email_verified": True}) == "admin")
check("ADMIN_EMAILS with an unverified email is not",
      role({}, {"email": "boss@example.com", "email_verified": False}) == "user")
check("an email not in ADMIN_EMAILS is not",
      role({}, {"email": "student@example.com", "email_verified": True}) == "user")
check("a junk role value is not admin", role({"role": "Admin "}, {}) == "user")

# --- signed out ---------------------------------------------------------------

anon = client()
r = anon.get("/generate")
check("signed out: /generate sends you to log in",
      r.status_code == 302 and "/login" in r.headers["Location"])
check("signed out: generate API is 401", generate(anon).status_code == 401)
check("signed out: no Generate link", b">Generate<" not in anon.get("/fitch").data)

# --- regular users --------------------------------------------------------------

for cookie in ("cookie-user", "cookie-old-user", "cookie-env-unverified"):
    c = client(cookie)
    who = cookie[len("cookie-"):]
    made.clear()
    saved.clear()
    check("%s: /generate is 403" % who, c.get("/generate").status_code == 403)
    r = generate(c)
    check("%s: generate API is 403" % who, r.status_code == 403
          and "admin" in (r.get_json() or {}).get("error", ""))
    check("%s: the generator never ran" % who, not made and not saved)
    check("%s: saved-questions API is 403" % who,
          c.get("/api/questions?chapter=5").status_code == 403)
    page = c.get("/fitch")
    check("%s: can still practise" % who, page.status_code == 200)
    check("%s: no Generate link in the nav" % who,
          b">Generate<" not in page.data and b'href="/generate' not in page.data)
    r = c.get("/practice?chapter=5&difficulty=easy")
    check("%s: an empty level is not sent to Generate" % who,
          r.status_code == 302 and r.headers["Location"].endswith("/dashboard"))

# A role sent by the browser is ignored: nothing reads it.
ABOUT = {"gender": "female", "age": 17, "school": "Test High School",
         "nationality": "South Korea"}
c = client("cookie-user")
c.post("/api/profile", json={"username": "student", "role": "admin",
                             "about": dict(ABOUT, role="admin")})
check("a profile edit never carries a role",
      profile_edits and not any("role" in str(e) for e in profile_edits))
check("a user cannot claim admin from the browser",
      c.get("/generate").status_code == 403)

# --- admins -----------------------------------------------------------------------

for cookie in ("cookie-role-admin", "cookie-env-admin"):
    c = client(cookie)
    who = cookie[len("cookie-"):]
    made.clear()
    saved.clear()
    page = c.get("/generate")
    check("%s: /generate opens" % who, page.status_code == 200)
    check("%s: Generate link in the nav" % who,
          b">Generate<" in c.get("/fitch").data)
    r = generate(c)
    body = r.get_json() or {}
    check("%s: can generate" % who, r.status_code == 200
          and len(body.get("questions") or []) == 1 and made == [1])
    check("%s: the question is saved under them" % who,
          saved == [ACCOUNTS[cookie][0]["uid"]])
    check("%s: saved-questions API opens" % who,
          c.get("/api/questions?chapter=5").status_code == 200)
    r = c.get("/practice?chapter=5&difficulty=easy")
    check("%s: an empty level points to Generate" % who,
          r.status_code == 302 and "/generate" in r.headers["Location"])

# Taking the address out of ADMIN_EMAILS takes the access away again.
os.environ["ADMIN_EMAILS"] = ""
check("removed from ADMIN_EMAILS: 403 again",
      client("cookie-env-admin").get("/generate").status_code == 403)
check("the Firestore role does not depend on ADMIN_EMAILS",
      client("cookie-role-admin").get("/generate").status_code == 200)

failed = [label for label, ok in checks if not ok]
print("%d/%d passed" % (len(checks) - len(failed), len(checks)))
if failed:
    print("FAILED:", ", ".join(failed))
    raise SystemExit(1)
