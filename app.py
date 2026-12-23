import os
from flask import Flask, request, redirect, session, render_template_string, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-key-change-me-4080")

USERS = {
    "user": "password",
    "admin": "password1",
}

LOGIN_HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Secure Portal — Sign In</title>
<style>
:root { --bg:#0a0e14; --panel:#111821; --accent:#3ddc84; --text:#e6edf3; --muted:#8b949e; --danger:#ff6b6b; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--text); min-height:100vh; display:grid; place-items:center; }
.card { background:var(--panel); padding:2.5rem; border-radius:14px; width:100%; max-width:380px; box-shadow:0 20px 60px rgba(0,0,0,.6); border:1px solid #1f2a37; }
h1 { font-size:1.4rem; margin-bottom:.4rem; }
p.sub { color:var(--muted); font-size:.85rem; margin-bottom:1.6rem; }
label { display:block; font-size:.78rem; color:var(--muted); margin-bottom:.35rem; text-transform:uppercase; letter-spacing:.08em; }
input { width:100%; padding:.75rem .9rem; margin-bottom:1rem; border-radius:8px; border:1px solid #243040; background:#0d141c; color:var(--text); font-size:.95rem; }
input:focus { outline:none; border-color:var(--accent); }
button { width:100%; padding:.85rem; border:none; border-radius:8px; background:var(--accent); color:#06140b; font-weight:700; cursor:pointer; }
button:hover { filter:brightness(1.1); }
.err { color:var(--danger); font-size:.82rem; margin-bottom:1rem; text-align:center; }
.foot { margin-top:1.4rem; text-align:center; font-size:.75rem; color:var(--muted); }
</style>
</head>
<body>
<form class="card" method="post" action="{{ url_for('login') }}">
<h1>🛡 Secure Portal</h1>
<p class="sub">Sign in to continue</p>
{% if error %}<div class="err">{{ error }}</div>{% endif %}
<label for="u">Username</label>
<input id="u" name="username" autocomplete="username" required autofocus>
<label for="p">Password</label>
<input id="p" name="password" type="password" autocomplete="current-password" required>
<button type="submit">Sign In</button>
<div class="foot">Protected by ratman4080 v4080</div>
</form>
</body>
</html>
"""

DASH_HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CyberSec Test — Dashboard</title>
<style>
:root { --bg:#0a0e14; --panel:#111821; --accent:#3ddc84; --text:#e6edf3; --muted:#8b949e; --warn:#ffb454; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--text); }
header { padding:1.2rem 2rem; border-bottom:1px solid #1f2a37; display:flex; justify-content:space-between; align-items:center; }
header h1 { font-size:1.1rem; }
header a { color:var(--muted); text-decoration:none; font-size:.85rem; }
header a:hover { color:var(--accent); }
main { max-width:900px; margin:2.5rem auto; padding:0 1.5rem; }
.panel { background:var(--panel); border:1px solid #1f2a37; border-radius:12px; padding:2rem; margin-bottom:1.5rem; }
h2 { font-size:1.2rem; margin-bottom:.6rem; }
p.lead { color:var(--muted); font-size:.9rem; margin-bottom:1.5rem; }
.row { display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:1.2rem; }
.stat { flex:1; min-width:140px; background:#0d141c; border-radius:8px; padding:1rem; border:1px solid #1f2a37; }
.stat .v { font-size:1.5rem; font-weight:700; color:var(--accent); }
.stat .l { font-size:.75rem; color:var(--muted); text-transform:uppercase; letter-spacing:.08em; }
button.run { padding:.8rem 1.6rem; border:none; border-radius:8px; background:var(--accent); color:#06140b; font-weight:700; cursor:pointer; }
button.run:disabled { opacity:.5; cursor:wait; }
#log { margin-top:1rem; background:#0d141c; border-radius:8px; padding:1rem; font-family:'Consolas',monospace; font-size:.82rem; color:var(--muted); height:220px; overflow-y:auto; border:1px solid #1f2a37; }
#log div { padding:.15rem 0; }
#log .ok { color:var(--accent); }
#log .warn { color:var(--warn); }
</style>
</head>
<body>
<header>
<h1>🛡 CyberSec Test Console</h1>
<a href="{{ url_for('logout') }}">Sign out ({{ user }})</a>
</header>
<main>
<div class="panel">
<h2>System Overview</h2>
<p class="lead">Mock security test harness. Simulated checks only — no live scanning.</p>
<div class="row">
<div class="stat"><div class="v" id="s-port">—</div><div class="l">Ports Scanned</div></div>
<div class="stat"><div class="v" id="s-vuln">—</div><div class="l">Findings</div></div>
<div class="stat"><div class="v" id="s-score">—</div><div class="l">Score</div></div>
</div>
<button class="run" id="runBtn">▶ Run Security Test</button>
<div id="log"><div>Awaiting test run…</div></div>
</div>
</main>
<script>
const log = document.getElementById('log');
const btn = document.getElementById('runBtn');
const steps = [
['Starting port scan…', ''],
['[22]   SSH open', 'ok'],
['[80]   HTTP open', 'ok'],
['[443]  HTTPS open', 'ok'],
['[3306] MySQL exposed', 'warn'],
['Checking TLS config…', ''],
['TLS 1.3 — OK', 'ok'],
['Checking headers…', ''],
['Missing: CSP, X-Frame-Options', 'warn'],
['Checking default creds…', ''],
['Admin panel reachable', 'warn'],
['Running final tally…', ''],
['Test complete. 2 findings, 1 critical.', 'ok'],
];
btn.addEventListener('click', () => {
btn.disabled = true;
log.innerHTML = '';
let i = 0, ports = 0, vulns = 0;
const tick = () => {
if (i >= steps.length) {
document.getElementById('s-port').textContent = ports;
document.getElementById('s-vuln').textContent = vulns;
document.getElementById('s-score').textContent = '72';
btn.disabled = false;
return;
}
const [txt, cls] = steps[i];
const d = document.createElement('div');
d.textContent = txt;
if (cls) d.className = cls;
log.appendChild(d);
log.scrollTop = log.scrollHeight;
if (txt.includes('open') || txt.includes('exposed')) ports++;
if (cls === 'warn') vulns++;
i++;
setTimeout(tick, 380);
};
tick();
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    if session.get("auth"):
        return redirect(url_for("dashboard"))
    return render_template_string(LOGIN_HTML, error=None)

@app.route("/login", methods=["POST"])
def login():
    u = request.form.get("username", "")
    p = request.form.get("password", "")
    if USERS.get(u) == p:
        session["auth"] = True
        session["user"] = u
        return redirect(url_for("dashboard"))
    return render_template_string(LOGIN_HTML, error="Invalid username or password.")

@app.route("/dashboard")
def dashboard():
    if not session.get("auth"):
        return redirect(url_for("index"))
    return render_template_string(DASH_HTML, user=session.get("user", "user"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
