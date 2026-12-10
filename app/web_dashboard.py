import csv
import io
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from flask import (
    Flask,
    Response,
    redirect,
    render_template_string,
    request,
    send_from_directory,
    session,
    url_for,
)

from app.database import (
    add_public_report,
    create_default_admin,
    fetch_incidents,
    fetch_public_reports,
    init_db,
    update_incident_status,
    update_public_report_status,
    verify_admin,
)

BASE_DIR = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = BASE_DIR / "evidence"
PUBLIC_EVIDENCE_DIR = BASE_DIR / "public_evidence"

app = Flask(__name__)
app.secret_key = "cleancity-ai-local-demo-key"

DASHBOARD_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CleanCity AI — Municipal &amp; Citizen Portal</title>
  <style>
    :root {
        --bg: #071525;
        --surface: rgba(15, 35, 56, 0.88);
        --surface-light: rgba(25, 52, 77, 0.85);
        --text: #eaf4ff;
        --muted: #91a9bf;
        --border: rgba(148, 190, 220, 0.16);
        --primary: #06b6d4;
        --primary-hover: #0891b2;
        --blue: #38bdf8;
        --green: #22c55e;
        --radius: 14px;
        --shadow: 0 10px 35px rgba(0, 0, 0, 0.2);
    }

    *,
    *::before,
    *::after {
        box-sizing: border-box;
    }

    html {
        scroll-behavior: smooth;
    }

    body {
        margin: 0;
        font-family: "Segoe UI", Arial, sans-serif;
        background: var(--bg);
        color: var(--text);
        line-height: 1.5;
        overflow-x: hidden;
        position: relative;
    }

    body::before,
    body::after {
        content: "";
        position: fixed;
        width: 500px;
        height: 500px;
        border-radius: 50%;
        filter: blur(110px);
        opacity: 0.18;
        z-index: -1;
        pointer-events: none;
    }

    body::before {
        background: #0284c7;
        top: -180px;
        left: -150px;
        animation: floatOne 12s ease-in-out infinite alternate;
    }

    body::after {
        background: #06b6d4;
        bottom: -200px;
        right: -150px;
        animation: floatTwo 15s ease-in-out infinite alternate;
    }

    @keyframes floatOne {
        from { transform: translate(0, 0); }
        to { transform: translate(150px, 120px); }
    }

    @keyframes floatTwo {
        from { transform: translate(0, 0); }
        to { transform: translate(-130px, -100px); }
    }

    .topbar {
        background: rgba(5, 18, 34, 0.88);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        color: #ffffff;
        padding: 20px 32px;
        border-bottom: 1px solid var(--border);
        position: sticky;
        top: 0;
        z-index: 100;
        box-shadow: 0 5px 25px rgba(0, 0, 0, 0.2);
    }

    .topbar-inner {
        max-width: 1280px;
        margin: 0 auto;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
    }

    .brand h1 {
        margin: 0;
        font-size: 25px;
        font-weight: 800;
        letter-spacing: -0.8px;
        color: #38bdf8;
        background: linear-gradient(90deg, #ffffff, #38bdf8);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .brand p {
        margin: 5px 0 0;
        font-size: 13px;
        color: #9db9d0;
    }

    .auth-controls {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
    }

    .auth-form {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }

    .auth-form input[type="text"],
    .auth-form input[type="password"] {
        width: 165px;
        padding: 9px 11px;
    }

    .session-pill {
        color: #67e8f9;
        padding: 7px 14px;
        background: rgba(6, 182, 212, 0.12);
        border: 1px solid rgba(6, 182, 212, 0.3);
        border-radius: 30px;
        font-size: 12.5px;
        font-weight: 600;
    }

    .auth-error {
        color: #f87171;
        font-size: 12.5px;
        font-weight: 600;
    }

    .btn-secondary {
        display: inline-block;
        padding: 9px 14px;
        font-size: 13px;
        font-weight: 700;
        color: #e2e8f0;
        text-decoration: none;
        background: rgba(30, 41, 59, 0.9);
        border: 1px solid var(--border);
        border-radius: 8px;
        transition: all 0.25s ease;
    }

    .btn-secondary:hover {
        border-color: var(--primary);
        color: #ffffff;
    }

    .container {
        max-width: 1280px;
        margin: 32px auto 60px;
        padding: 0 24px;
        animation: pageEnter 0.8s ease both;
    }

    @keyframes pageEnter {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
        gap: 18px;
        margin-bottom: 28px;
    }

    .stat-card {
        position: relative;
        overflow: hidden;
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 22px;
        box-shadow: var(--shadow);
        backdrop-filter: blur(12px);
        transition: transform 0.3s ease,
                    border-color 0.3s ease,
                    box-shadow 0.3s ease;
        animation: cardEnter 0.7s ease both;
    }

    .stat-card:nth-child(2) { animation-delay: 0.1s; }
    .stat-card:nth-child(3) { animation-delay: 0.2s; }
    .stat-card:nth-child(4) { animation-delay: 0.3s; }

    @keyframes cardEnter {
        from {
            opacity: 0;
            transform: translateY(25px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .stat-card::before {
        content: "";
        position: absolute;
        width: 130px;
        height: 130px;
        right: -50px;
        top: -55px;
        background: var(--primary);
        opacity: 0.12;
        border-radius: 50%;
        transition: transform 0.4s ease;
    }

    .stat-card:hover {
        transform: translateY(-7px);
        border-color: rgba(56, 189, 248, 0.5);
        box-shadow: 0 15px 40px rgba(2, 132, 199, 0.15);
    }

    .stat-card:hover::before {
        transform: scale(1.6);
    }

    .stat-label {
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: var(--muted);
    }

    .stat-value {
        margin-top: 10px;
        font-size: 32px;
        font-weight: 800;
        color: #7dd3fc;
    }

    .card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 24px;
        box-shadow: var(--shadow);
        margin-bottom: 30px;
        backdrop-filter: blur(12px);
        transition: border-color 0.3s ease;
    }

    .card:hover {
        border-color: rgba(56, 189, 248, 0.35);
    }

    .card-title {
        margin: 0 0 18px;
        font-size: 18px;
        font-weight: 700;
        color: #e0f2fe;
    }

    .form-grid {
        display: grid;
        grid-template-columns: 1fr 1.6fr auto auto;
        gap: 12px;
        align-items: center;
    }

    input[type="text"],
    input[type="password"],
    input[type="file"],
    select {
        width: 100%;
        padding: 11px 13px;
        font-size: 13.5px;
        color: var(--text);
        background: rgba(3, 18, 34, 0.8);
        border: 1px solid #29445d;
        border-radius: 8px;
        outline: none;
        transition: all 0.25s ease;
    }

    input[type="text"]:focus,
    input[type="password"]:focus,
    select:focus {
        border-color: var(--primary);
        box-shadow: 0 0 0 3px rgba(6, 182, 212, 0.15);
        background: #102a42;
    }

    input::placeholder {
        color: #7892aa;
    }

    select option {
        background: #102a42;
        color: #ffffff;
    }

    button {
        position: relative;
        overflow: hidden;
        padding: 11px 17px;
        font-size: 13.5px;
        font-weight: 700;
        color: #ffffff;
        background: linear-gradient(135deg, #0284c7, #06b6d4);
        border: none;
        border-radius: 8px;
        cursor: pointer;
        white-space: nowrap;
        transition: all 0.3s ease;
    }

    button:hover {
        background: linear-gradient(135deg, #0369a1, #0891b2);
        transform: translateY(-2px);
        box-shadow: 0 7px 20px rgba(6, 182, 212, 0.25);
    }

    button:active {
        transform: scale(0.96);
    }

    .section-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        margin: 32px 0 14px;
    }

    .section-header h2 {
        margin: 0;
        font-size: 19px;
        font-weight: 750;
        color: #e0f2fe;
    }

    .section-meta {
        font-size: 12.5px;
        color: var(--muted);
    }

    .toolbar-controls {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        align-items: center;
    }

    .toolbar-controls input[type="text"] {
        width: 230px;
        padding: 8px 12px;
    }

    .toolbar-controls select {
        width: auto;
        min-width: 145px;
        padding: 8px 12px;
    }

    .filter-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }

    .filter-btn {
        padding: 7px 13px;
        font-size: 12.5px;
        background: rgba(15, 35, 56, 0.9);
        color: var(--muted);
        border: 1px solid var(--border);
        border-radius: 20px;
        transform: none;
        box-shadow: none;
    }

    .filter-btn:hover {
        background: rgba(6, 182, 212, 0.14);
        color: #e0f2fe;
        transform: none;
        box-shadow: none;
    }

    .filter-btn.active {
        background: linear-gradient(135deg, #0284c7, #06b6d4);
        color: #ffffff;
        border-color: transparent;
    }

    .table-wrap {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        box-shadow: var(--shadow);
        overflow-x: auto;
        backdrop-filter: blur(12px);
    }

    table {
        width: 100%;
        border-collapse: collapse;
        min-width: 780px;
    }

    th, td {
        padding: 15px 14px;
        border-bottom: 1px solid var(--border);
        text-align: left;
        vertical-align: middle;
        font-size: 13.5px;
    }

    th {
        background: rgba(8, 30, 49, 0.95);
        color: #7dd3fc;
        font-weight: 700;
        font-size: 11.5px;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }

    tbody tr {
        transition: background 0.25s ease;
    }

    tbody tr:hover {
        background: rgba(6, 182, 212, 0.08);
    }

    tbody tr:last-child td {
        border-bottom: none;
    }

    td strong {
        color: #bae6fd;
    }

    .evidence-img {
        width: 136px;
        height: 88px;
        object-fit: cover;
        border-radius: 8px;
        border: 1px solid var(--border);
        display: block;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .evidence-img:hover {
        transform: scale(1.07);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4);
    }

    .badge {
        display: inline-block;
        padding: 5px 11px;
        border-radius: 30px;
        font-size: 11.5px;
        font-weight: 700;
        white-space: nowrap;
    }

    .Pending {
        background: rgba(245, 158, 11, 0.14);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }

    .Verified {
        background: rgba(56, 189, 248, 0.13);
        color: #7dd3fc;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }

    .Resolved {
        background: rgba(34, 197, 94, 0.13);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.3);
    }

    .False {
        background: rgba(239, 68, 68, 0.13);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }

    .review-form {
        display: flex;
        flex-direction: column;
        gap: 8px;
        min-width: 185px;
    }

    .inline-form {
        display: flex;
        gap: 8px;
        align-items: center;
    }

    .muted-note {
        color: var(--muted);
        font-size: 12px;
    }

    @media (max-width: 820px) {
        .form-grid {
            grid-template-columns: 1fr;
        }

        .toolbar-controls input[type="text"],
        .toolbar-controls select {
            width: 100%;
        }

        .topbar {
            padding: 18px;
        }

        .container {
            padding: 0 15px;
        }

        .stats-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }

    @media (max-width: 480px) {
        .stats-grid {
            grid-template-columns: 1fr;
        }

        .brand h1 {
            font-size: 21px;
        }

        .card {
            padding: 16px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
        }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <h1>CleanCity AI</h1>
        <p>Automated Litter Detection, Evidence Logging &amp; Municipal Response Portal</p>
      </div>
      <div class="auth-controls">
        {% if admin_user %}
          <span class="session-pill">Admin: {{ admin_user }}</span>
          <a class="btn-secondary" href="{{ url_for('logout') }}">Logout</a>
        {% else %}
          <form class="auth-form" method="post" action="{{ url_for('login') }}">
            <input type="text" name="username" placeholder="Admin username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Admin Login</button>
          </form>
        {% endif %}
        {% if login_error %}
          <span class="auth-error">{{ login_error }}</span>
        {% endif %}
      </div>
    </div>
  </header>

  <main class="container">
    {% set pending_count = incidents | selectattr('status', 'equalto', 'Pending') | list | length %}
    {% set resolved_count = incidents | selectattr('status', 'equalto', 'Resolved') | list | length %}

    <section class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">AI Camera Incidents</div>
        <div class="stat-value">{{ incidents|length }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Pending Review</div>
        <div class="stat-value">{{ pending_count }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Resolved Incidents</div>
        <div class="stat-value">{{ resolved_count }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Citizen Reports</div>
        <div class="stat-value">{{ reports|length }}</div>
      </div>
    </section>

    <section class="card">
      <h2 class="card-title">Submit Citizen Waste Report</h2>
      <form class="form-grid" method="post" action="{{ url_for('submit_report') }}" enctype="multipart/form-data">
        <input type="text" name="location" placeholder="Location (e.g., Bus Stand Rd)" required>
        <input type="text" name="description" placeholder="Describe the waste spot or issue..." required>
        <input type="file" name="photo" accept="image/*">
        <button type="submit">Submit Report</button>
      </form>
    </section>

    <div class="section-header">
      <div>
        <h2>AI Camera Incidents</h2>
        <span class="section-meta">
          {% if admin_user %}
            Authority review unlocked — update status and remarks below
          {% else %}
            Sign in as admin to update incident status or remarks
          {% endif %}
        </span>
      </div>
      <div class="toolbar-controls">
        <a class="btn-secondary" href="{{ url_for('export_incidents_csv') }}">Export CSV</a>
        <input type="text" id="incidentSearch" placeholder="Search location, type, or remarks...">
        <select id="cameraFilter">
          <option value="All">All Cameras</option>
          {% for inc in incidents %}
            <option value="{{ inc.camera_id }}">{{ inc.camera_id }}</option>
          {% endfor %}
        </select>
        <div class="filter-bar" id="incidentFilters">
          <button type="button" class="filter-btn active" data-filter="All">All</button>
          <button type="button" class="filter-btn" data-filter="Pending">Pending</button>
          <button type="button" class="filter-btn" data-filter="Verified">Verified</button>
          <button type="button" class="filter-btn" data-filter="Resolved">Resolved</button>
          <button type="button" class="filter-btn" data-filter="False Alarm">False Alarm</button>
        </div>
      </div>
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Incident</th>
            <th>Date &amp; Time</th>
            <th>Location</th>
            <th>Conf.</th>
            <th>Evidence</th>
            <th>Status</th>
            {% if admin_user %}<th>Review Action</th>{% endif %}
          </tr>
        </thead>
        <tbody>
          {% for inc in incidents %}
          {% set fname = inc.evidence_path.replace('\\\\', '/').split('/')[-1] if inc.evidence_path else '' %}
          <tr
            data-status="{{ inc.status }}"
            data-camera="{{ inc.camera_id }}"
            data-search="{{ (inc.incident_type ~ ' ' ~ inc.location ~ ' ' ~ inc.camera_id ~ ' ' ~ (inc.admin_remarks or '')) | lower }}"
          >
            <td><strong>#{{ inc.incident_id }}</strong></td>
            <td>
              <div><strong>{{ inc.incident_type }}</strong></div>
              <div class="muted-note">{{ inc.admin_remarks or 'No remarks yet' }}</div>
            </td>
            <td>
              <div>{{ inc.date }}</div>
              <div class="muted-note">{{ inc.time }}</div>
            </td>
            <td>
              <div>{{ inc.location }}</div>
              <div class="muted-note">{{ inc.camera_id }}</div>
            </td>
            <td><strong>{{ "%.0f"|format((inc.confidence or 0) * 100) }}%</strong></td>
            <td>
              {% if fname %}
                <a href="{{ url_for('serve_evidence', filename=fname) }}" target="_blank">
                  <img class="evidence-img" src="{{ url_for('serve_evidence', filename=fname) }}" alt="Evidence">
                </a>
              {% else %}
                <span class="muted-note">No image</span>
              {% endif %}
            </td>
            <td><span class="badge {{ inc.status.split()[0] }}">{{ inc.status }}</span></td>
            {% if admin_user %}
            <td>
              <form class="review-form" method="post" action="{{ url_for('update_status', incident_id=inc.incident_id) }}">
                <select name="status">
                  {% for st in ['Pending', 'Verified', 'Resolved', 'False Alarm'] %}
                    <option value="{{ st }}" {% if inc.status == st %}selected{% endif %}>{{ st }}</option>
                  {% endfor %}
                </select>
                <input type="text" name="remarks" placeholder="Admin remarks..." value="{{ inc.admin_remarks or '' }}">
                <button type="submit">Update</button>
              </form>
            </td>
            {% endif %}
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div class="section-header">
      <div>
        <h2>Citizen Public Reports</h2>
        <span class="section-meta">Community-submitted waste sightings</span>
      </div>
      <div class="toolbar-controls">
        <a class="btn-secondary" href="{{ url_for('export_reports_csv') }}">Export CSV</a>
      </div>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Date</th>
            <th>Location</th>
            <th>Description</th>
            <th>Photo</th>
            <th>Status</th>
            {% if admin_user %}<th>Action</th>{% endif %}
          </tr>
        </thead>
        <tbody>
          {% for rep in reports %}
          {% set rname = rep.image_path.replace('\\\\', '/').split('/')[-1] if rep.image_path else '' %}
          <tr>
            <td><strong>#{{ rep.report_id }}</strong></td>
            <td>{{ rep.report_date }}</td>
            <td>{{ rep.location }}</td>
            <td>{{ rep.description }}</td>
            <td>
              {% if rname %}
                <a href="{{ url_for('serve_public_evidence', filename=rname) }}" target="_blank">
                  <img class="evidence-img" src="{{ url_for('serve_public_evidence', filename=rname) }}" alt="Public report photo">
                </a>
              {% else %}
                <span class="muted-note">No photo</span>
              {% endif %}
            </td>
            <td><span class="badge {{ rep.status.split()[0] }}">{{ rep.status }}</span></td>
            {% if admin_user %}
            <td>
              <form class="inline-form" method="post" action="{{ url_for('update_report', report_id=rep.report_id) }}">
                <select name="status">
                  {% for st in ['Pending', 'Verified', 'Resolved'] %}
                    <option value="{{ st }}" {% if rep.status == st %}selected{% endif %}>{{ st }}</option>
                  {% endfor %}
                </select>
                <button type="submit">Save</button>
              </form>
            </td>
            {% endif %}
          </tr>
          {% else %}
          <tr><td colspan="{{ 7 if admin_user else 6 }}" class="muted-note">No public reports submitted yet.</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </main>

  <script>
    const filterButtons = document.querySelectorAll("#incidentFilters .filter-btn");
    const searchInput = document.getElementById("incidentSearch");
    const cameraSelect = document.getElementById("cameraFilter");
    const incidentRows = document.querySelectorAll("tbody tr[data-status]");

    if (cameraSelect) {
      const seen = new Set();
      Array.from(cameraSelect.options).forEach((opt) => {
        if (opt.value === "All") return;
        if (seen.has(opt.value)) opt.remove();
        else seen.add(opt.value);
      });
    }

    let activeStatus = "All";

    function applyIncidentFilters() {
      const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
      const camera = cameraSelect ? cameraSelect.value : "All";

      incidentRows.forEach((row) => {
        const matchesStatus = activeStatus === "All" || row.dataset.status === activeStatus;
        const matchesCamera = camera === "All" || row.dataset.camera === camera;
        const matchesQuery = !query || (row.dataset.search || "").includes(query);
        row.style.display = (matchesStatus && matchesCamera && matchesQuery) ? "" : "none";
      });
    }

    filterButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        filterButtons.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        activeStatus = btn.dataset.filter;
        applyIncidentFilters();
      });
    });

    if (searchInput) searchInput.addEventListener("input", applyIncidentFilters);
    if (cameraSelect) cameraSelect.addEventListener("change", applyIncidentFilters);
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    init_db()
    create_default_admin()
    incidents = fetch_incidents()
    reports = fetch_public_reports()
    login_error = session.pop("login_error", None)
    return render_template_string(
        DASHBOARD_HTML,
        incidents=incidents,
        reports=reports,
        admin_user=session.get("admin_user"),
        login_error=login_error,
    )


@app.route("/login", methods=["POST"])
def login():
    init_db()
    create_default_admin()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    admin = verify_admin(username, password)
    if admin:
        session["admin_user"] = admin["username"]
    else:
        session["login_error"] = "Invalid admin credentials"
    return redirect(url_for("index"))


@app.route("/logout")
def logout():
    session.pop("admin_user", None)
    return redirect(url_for("index"))


@app.route("/evidence/<path:filename>")
def serve_evidence(filename: str):
    return send_from_directory(EVIDENCE_DIR, filename)


@app.route("/public-evidence/<path:filename>")
def serve_public_evidence(filename: str):
    return send_from_directory(PUBLIC_EVIDENCE_DIR, filename)


@app.route("/report", methods=["POST"])
def submit_report():
    init_db()
    location = request.form.get("location", "").strip()
    description = request.form.get("description", "").strip()
    photo = request.files.get("photo")
    saved_path = ""

    if photo and photo.filename:
        PUBLIC_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
        ext = Path(photo.filename).suffix.lower() or ".jpg"
        safe_name = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:6]}{ext}"
        target = PUBLIC_EVIDENCE_DIR / safe_name
        photo.save(target)
        saved_path = str(target)

    if location and description:
        add_public_report(
            location=location,
            description=description,
            report_date=datetime.now().strftime("%Y-%m-%d"),
            image_path=saved_path,
            status="Pending",
        )

    return redirect(url_for("index"))


@app.route("/update/<int:incident_id>", methods=["POST"])
def update_status(incident_id: int):
    if not session.get("admin_user"):
        return redirect(url_for("index"))
    status = request.form.get("status", "Pending")
    remarks = request.form.get("remarks", "").strip()
    update_incident_status(incident_id=incident_id, status=status, admin_remarks=remarks)
    return redirect(url_for("index"))


@app.route("/update-report/<int:report_id>", methods=["POST"])
def update_report(report_id: int):
    if not session.get("admin_user"):
        return redirect(url_for("index"))
    status = request.form.get("status", "Pending")
    update_public_report_status(report_id=report_id, status=status)
    return redirect(url_for("index"))


@app.route("/export/incidents.csv")
def export_incidents_csv():
    init_db()
    incidents = fetch_incidents()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "incident_id", "incident_type", "date", "time",
        "camera_id", "location", "confidence", "status",
        "admin_remarks", "evidence_path",
    ])
    for inc in incidents:
        writer.writerow([
            inc.get("incident_id"), inc.get("incident_type"),
            inc.get("date"), inc.get("time"), inc.get("camera_id"),
            inc.get("location"), inc.get("confidence"), inc.get("status"),
            inc.get("admin_remarks") or "", inc.get("evidence_path") or "",
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=cleancity_incidents.csv"},
    )


@app.route("/export/reports.csv")
def export_reports_csv():
    init_db()
    reports = fetch_public_reports()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "report_id", "report_date", "location",
        "description", "status", "image_path",
    ])
    for rep in reports:
        writer.writerow([
            rep.get("report_id"), rep.get("report_date"),
            rep.get("location"), rep.get("description"),
            rep.get("status"), rep.get("image_path") or "",
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=cleancity_public_reports.csv"},
    )


if __name__ == "__main__":
    init_db()
    create_default_admin()
    print("Starting CleanCity AI Dashboard at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)