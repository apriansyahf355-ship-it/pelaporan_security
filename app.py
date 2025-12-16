from flask import (
    Flask, request, redirect, url_for,
    session, flash, render_template_string
)
from functools import wraps
from werkzeug.utils import secure_filename
from datetime import datetime, date, timedelta
import os

from db import get_db

app = Flask(__name__)
app.secret_key = "rahasia-ganti-sendiri"  # ganti di produksi

# Folder upload foto (kalau dipakai)
UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ============== TEMPLATE DASAR (BASE) ==============

BASE_HTML = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <title>{{ title or "Pelaporan Security" }}</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <!-- Bootstrap 5 -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body {
      background-color: #f5f7fb;
    }
    .navbar-brand {
      font-weight: 600;
      letter-spacing: 0.03em;
    }
    .card {
      border-radius: 0.8rem;
      border: none;
      box-shadow: 0 8px 16px rgba(15, 23, 42, 0.06);
    }
    .btn-rounded {
      border-radius: 999px;
    }
    .badge-pill {
      border-radius: 999px;
      padding: 0.35rem 0.75rem;
    }
    .page-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 1.5rem;
    }
    .page-header h2 {
      margin-bottom: 0;
      font-weight: 600;
    }
    .sidebar {
      min-height: calc(100vh - 56px); /* tinggi layar - tinggi navbar */
      border-right: 1px solid #e2e8f0;
      background: #ffffff;
      padding-top: 1rem;
    }
    .sidebar .nav-link {
      color: #4b5563;
      font-size: 0.95rem;
      border-radius: 0.5rem;
      margin-bottom: 0.25rem;
    }
    .sidebar .nav-link.active,
    .sidebar .nav-link:hover {
      background-color: #0d6efd1a;
      color: #0d6efd;
    }
    @media (max-width: 991.98px) {
      .sidebar {
        min-height: auto;
      }
    }
  </style>
</head>
<body>

<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
  <div class="container-fluid">
    <a class="navbar-brand" href="{{ url_for('index') }}">Pelaporan Security</a>
    <button class="navbar-toggler" type="button" data-bs-toggle="offcanvas" data-bs-target="#offcanvasSidebar">
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="d-none d-lg-flex ms-auto align-items-center me-3">
      {% if session.get('user_id') %}
        <span class="text-light small me-3">
          {{ session.get('username') }} ({{ session.get('role') }})
        </span>
        <a class="btn btn-outline-light btn-sm btn-rounded" href="{{ url_for('logout') }}">Logout</a>
      {% else %}
        <a class="btn btn-outline-light btn-sm btn-rounded" href="{{ url_for('login') }}">Login</a>
      {% endif %}
    </div>
  </div>
</nav>

<!-- Sidebar Offcanvas untuk mobile -->
<div class="offcanvas offcanvas-start" tabindex="-1" id="offcanvasSidebar">
  <div class="offcanvas-header">
    <h5 class="offcanvas-title">Menu</h5>
    <button type="button" class="btn-close" data-bs-dismiss="offcanvas"></button>
  </div>
  <div class="offcanvas-body">
    {% if session.get('user_id') %}
      <ul class="nav flex-column">
        {% if session.get('role') == 'security' %}
          <li class="nav-item">
            <a class="nav-link {% if request.endpoint=='list_laporan_saya' %}active{% endif %}"
               href="{{ url_for('list_laporan_saya') }}">Laporan Saya</a>
          </li>
          <li class="nav-item">
            <a class="nav-link {% if request.endpoint=='tambah_laporan' %}active{% endif %}"
               href="{{ url_for('tambah_laporan') }}">Tambah Laporan</a>
          </li>
        {% elif session.get('role') == 'supervisor' %}
          <li class="nav-item">
            <a class="nav-link {% if request.endpoint=='dashboard' %}active{% endif %}"
               href="{{ url_for('dashboard') }}">Dashboard</a>
          </li>
          <li class="nav-item">
            <a class="nav-link {% if request.endpoint in ['list_laporan_supervisor','detail_laporan'] %}active{% endif %}"
               href="{{ url_for('list_laporan_supervisor') }}">Semua Laporan</a>
          </li>
        {% endif %}
        <li class="nav-item mt-2">
          <a class="nav-link" href="{{ url_for('logout') }}">Logout</a>
        </li>
      </ul>
    {% else %}
      <a class="btn btn-primary btn-rounded" href="{{ url_for('login') }}">Login</a>
    {% endif %}
  </div>
</div>

<div class="container-fluid">
  <div class="row">
    <!-- Sidebar untuk layar besar -->
    <nav class="col-lg-2 d-none d-lg-block sidebar">
      <div class="px-3">
        {% if session.get('user_id') %}
          <div class="mb-3">
            <div class="small text-muted">Login sebagai</div>
            <div class="fw-semibold">{{ session.get('username') }}</div>
            <div class="text-muted small">{{ session.get('role')|capitalize }}</div>
          </div>
          <hr>
          <ul class="nav flex-column">
            {% if session.get('role') == 'security' %}
              <li class="nav-item">
                <a class="nav-link {% if request.endpoint=='list_laporan_saya' %}active{% endif %}"
                   href="{{ url_for('list_laporan_saya') }}">
                  📄 Laporan Saya
                </a>
              </li>
              <li class="nav-item">
                <a class="nav-link {% if request.endpoint=='tambah_laporan' %}active{% endif %}"
                   href="{{ url_for('tambah_laporan') }}">
                  ➕ Tambah Laporan
                </a>
              </li>
            {% elif session.get('role') == 'supervisor' %}
              <li class="nav-item">
                <a class="nav-link {% if request.endpoint=='dashboard' %}active{% endif %}"
                   href="{{ url_for('dashboard') }}">
                  📊 Dashboard
                </a>
              </li>
              <li class="nav-item">
                <a class="nav-link {% if request.endpoint in ['list_laporan_supervisor','detail_laporan'] %}active{% endif %}"
                   href="{{ url_for('list_laporan_supervisor') }}">
                  📁 Semua Laporan
                </a>
              </li>
            {% endif %}
            <li class="nav-item mt-3">
              <a class="nav-link" href="{{ url_for('logout') }}">🚪 Logout</a>
            </li>
          </ul>
        {% else %}
          <p class="text-muted small">Silakan login untuk mengakses menu.</p>
          <a class="btn btn-primary btn-sm btn-rounded" href="{{ url_for('login') }}">Login</a>
        {% endif %}
      </div>
    </nav>

    <!-- Konten utama -->
    <main class="col-lg-10 ms-auto mt-4">
      <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            {% for category, msg in messages %}
              <div class="alert alert-{{ category }} alert-dismissible fade show" role="alert">
                {{ msg }}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
              </div>
            {% endfor %}
          {% endif %}
        {% endwith %}

        {{ content|safe }}
      </div>
    </main>
  </div>
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

def render_page(title, inner_html, **context):
    return render_template_string(BASE_HTML, title=title, content=inner_html, **context)

# ============== HELPER AUTH / ROLE ==============

def login_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapped

def role_required(role_name):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if session.get('role') != role_name:
                flash("Anda tidak memiliki akses ke halaman ini.", "danger")
                if session.get('role') == 'security':
                    return redirect(url_for('list_laporan_saya'))
                else:
                    return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return wrapped
    return decorator

# ============== HALAMAN UTAMA ==============

@app.route("/")
def index():
    if 'user_id' in session:
        if session.get('role') == 'security':
            return redirect(url_for('list_laporan_saya'))
        else:
            return redirect(url_for('dashboard'))

    inner = """
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <div class="card p-4 p-md-5">
          <div class="card-body">
            <h1 class="display-6 fw-bold mb-3">Aplikasi Pelaporan Kegiatan Security</h1>
            <p class="text-muted mb-4">
              Sistem sederhana namun profesional untuk mencatat dan memantau laporan kegiatan security
              di PeTIK II Jombang, lengkap dengan tingkat perhatian, status baca, dan feedback atasan.
            </p>
            <div class="d-flex flex-wrap gap-2">
              <a href="{{ url_for('login') }}" class="btn btn-primary btn-lg btn-rounded">
                Masuk ke Sistem
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
    """
    return render_page("Beranda", inner)

# ============== LOGIN / LOGOUT ==============

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            flash("Login berhasil.", "success")
            if user["role"] == "security":
                return redirect(url_for("list_laporan_saya"))
            else:
                return redirect(url_for("dashboard"))
        else:
            flash("Username atau password salah.", "danger")

    inner = """
    <div class="row justify-content-center">
      <div class="col-md-5 col-lg-4">
        <div class="card p-4">
          <h2 class="mb-3 text-center">Login</h2>
          <p class="text-muted small text-center mb-4">
            Gunakan akun <strong>security</strong> atau <strong>supervisor</strong>.
          </p>
          <form method="post">
            <div class="mb-3">
              <label class="form-label">Username</label>
              <input type="text" name="username" class="form-control" required autofocus>
            </div>
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input type="password" name="password" class="form-control" required>
            </div>
            <button class="btn btn-primary w-100 btn-rounded">Login</button>
          </form>
        </div>
      </div>
    </div>
    """
    return render_page("Login", inner)

@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah logout.", "info")
    return redirect(url_for("login"))

# ============== LAPORAN: SECURITY ==============

@app.route("/laporan/saya")
@login_required
@role_required("security")
def list_laporan_saya():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT l.*, u.username AS nama_security
        FROM laporan l
        JOIN users u ON u.id = l.security_id
        WHERE l.security_id = %s
        ORDER BY l.created_at DESC
    """, (session["user_id"],))
    laporan = cur.fetchall()
    cur.close()
    conn.close()

    inner = """
    <div class="page-header">
      <h2>Laporan Saya</h2>
      <a href="{{ url_for('tambah_laporan') }}" class="btn btn-primary btn-rounded">
        + Buat Laporan Hari Ini
      </a>
    </div>

    <div class="card">
      <div class="card-body table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Tanggal</th>
              <th>Judul</th>
              <th>Tingkat</th>
              <th>Status Dibaca</th>
              <th>Dibuat</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            {% for row in laporan %}
            <tr>
              <td class="text-muted">#{{ row.id }}</td>
              <td>{{ row.tanggal }}</td>
              <td>{{ row.judul }}</td>
              <td>
                {% if row.tingkat_perhatian == 'merah' %}
                  <span class="badge bg-danger badge-pill">Merah</span>
                {% elif row.tingkat_perhatian == 'kuning' %}
                  <span class="badge bg-warning text-dark badge-pill">Kuning</span>
                {% else %}
                  <span class="badge bg-success badge-pill">Hijau</span>
                {% endif %}
              </td>
              <td>
                {% if row.status_dibaca %}
                  <span class="badge bg-success badge-pill">Sudah dibaca</span>
                {% else %}
                  <span class="badge bg-secondary badge-pill">Belum dibaca</span>
                {% endif %}
              </td>
              <td><small class="text-muted">{{ row.created_at }}</small></td>
              <td>
                <a href="{{ url_for('edit_laporan', laporan_id=row.id) }}" class="btn btn-sm btn-outline-warning">Edit</a>
                <a href="{{ url_for('hapus_laporan', laporan_id=row.id) }}"
                   class="btn btn-sm btn-outline-danger"
                   onclick="return confirm('Yakin hapus laporan ini?')">Hapus</a>
              </td>
            </tr>
            {% else %}
            <tr>
              <td colspan="7" class="text-center text-muted py-4">
                Belum ada laporan. Klik <strong>“Buat Laporan Hari Ini”</strong>.
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </div>
    """
    return render_page("Laporan Saya", inner, laporan=laporan)

@app.route("/laporan/tambah", methods=["GET", "POST"])
@login_required
@role_required("security")
def tambah_laporan():
    today = date.today()

    if request.method == "POST":
        tanggal_str = request.form["tanggal"]
        tanggal = date.fromisoformat(tanggal_str)
        if tanggal != today:
            flash("Laporan harus dilaporkan pada hari yang sama dengan kejadiannya.", "danger")
            return redirect(url_for("tambah_laporan"))

        judul = request.form["judul"].strip()
        detail = request.form["detail"].strip()
        catatan = request.form.get("catatan_khusus", "").strip()
        tingkat = request.form["tingkat_perhatian"]
        security_id = session["user_id"]

        foto_nama = None
        foto_file = request.files.get("foto")
        if foto_file and foto_file.filename:
            filename = secure_filename(foto_file.filename)
            path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            foto_file.save(path)
            foto_nama = filename

        conn = get_db()
        cur = conn.cursor()
        sql = """
            INSERT INTO laporan (
                tanggal, security_id, judul, detail,
                catatan_khusus, tingkat_perhatian,
                status_dibaca, supervisor_id, feedback, created_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, 0, NULL, NULL, NOW())
        """
        cur.execute(sql, (tanggal, security_id, judul, detail, catatan, tingkat))
        conn.commit()
        cur.close()
        conn.close()

        flash("Laporan berhasil dibuat.", "success")
        return redirect(url_for("list_laporan_saya"))

    inner = """
    <div class="page-header">
      <h2>Buat Laporan Hari Ini</h2>
    </div>

    <div class="card">
      <div class="card-body">
        <form method="post" enctype="multipart/form-data" class="row g-3">
          <div class="col-md-4">
            <label class="form-label">Tanggal Kejadian</label>
            <input type="date" name="tanggal" class="form-control"
                   value="{{ today }}" readonly required>
            <div class="form-text">Laporan hanya boleh untuk tanggal hari ini.</div>
          </div>

          <div class="col-12">
            <label class="form-label">Judul Laporan</label>
            <input type="text" name="judul" class="form-control" required>
          </div>

          <div class="col-12">
            <label class="form-label">Detail Laporan</label>
            <textarea name="detail" class="form-control" rows="4" required></textarea>
          </div>

          <div class="col-12">
            <label class="form-label">Catatan Khusus (opsional)</label>
            <textarea name="catatan_khusus" class="form-control" rows="3"></textarea>
          </div>

          <div class="col-md-4">
            <label class="form-label">Tingkat Perhatian</label>
            <select name="tingkat_perhatian" class="form-select" required>
              <option value="merah">Merah (Bahaya/Kritis)</option>
              <option value="kuning">Kuning (Perlu Perhatian)</option>
              <option value="hijau" selected>Hijau (Informasi)</option>
            </select>
          </div>

          <div class="col-md-8">
            <label class="form-label">Foto (opsional)</label>
            <input type="file" name="foto" class="form-control">
          </div>

          <div class="col-12 mt-3">
            <button class="btn btn-primary btn-rounded">Simpan Laporan</button>
            <a href="{{ url_for('list_laporan_saya') }}" class="btn btn-outline-secondary btn-rounded">Batal</a>
          </div>
        </form>
      </div>
    </div>
    """
    return render_page("Tambah Laporan", inner, today=today.isoformat())

@app.route("/laporan/edit/<int:laporan_id>", methods=["GET", "POST"])
@login_required
@role_required("security")
def edit_laporan(laporan_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT * FROM laporan
        WHERE id=%s AND security_id=%s
    """, (laporan_id, session["user_id"]))
    laporan = cur.fetchone()

    if not laporan:
        cur.close()
        conn.close()
        flash("Laporan tidak ditemukan atau bukan milik Anda.", "danger")
        return redirect(url_for("list_laporan_saya"))

    if request.method == "POST":
        judul = request.form["judul"].strip()
        detail = request.form["detail"].strip()
        catatan = request.form.get("catatan_khusus", "").strip()
        tingkat = request.form["tingkat_perhatian"]

        sql = """
            UPDATE laporan
            SET judul=%s, detail=%s, catatan_khusus=%s, tingkat_perhatian=%s
            WHERE id=%s
        """
        cur.execute(sql, (judul, detail, catatan, tingkat, laporan_id))
        conn.commit()
        cur.close()
        conn.close()
        flash("Laporan berhasil diupdate.", "success")
        return redirect(url_for("list_laporan_saya"))

    cur.close()
    conn.close()

    inner = """
    <div class="page-header">
      <h2>Edit Laporan</h2>
    </div>

    <div class="card">
      <div class="card-body">
        <form method="post" class="row g-3">
          <div class="col-md-4">
            <label class="form-label">Tanggal Kejadian</label>
            <input type="date" name="tanggal" class="form-control"
                   value="{{ laporan.tanggal }}" readonly>
          </div>

          <div class="col-12">
            <label class="form-label">Judul Laporan</label>
            <input type="text" name="judul" class="form-control"
                   value="{{ laporan.judul }}" required>
          </div>

          <div class="col-12">
            <label class="form-label">Detail Laporan</label>
            <textarea name="detail" class="form-control" rows="4" required>{{ laporan.detail }}</textarea>
          </div>

          <div class="col-12">
            <label class="form-label">Catatan Khusus</label>
            <textarea name="catatan_khusus" class="form-control" rows="3">{{ laporan.catatan_khusus or '' }}</textarea>
          </div>

          <div class="col-md-4">
            <label class="form-label">Tingkat Perhatian</label>
            <select name="tingkat_perhatian" class="form-select" required>
              <option value="merah"  {{ 'selected' if laporan.tingkat_perhatian=='merah'  else '' }}>Merah</option>
              <option value="kuning" {{ 'selected' if laporan.tingkat_perhatian=='kuning' else '' }}>Kuning</option>
              <option value="hijau"  {{ 'selected' if laporan.tingkat_perhatian=='hijau'  else '' }}>Hijau</option>
            </select>
          </div>

          <div class="col-12 mt-3">
            <button class="btn btn-primary btn-rounded">Simpan Perubahan</button>
            <a href="{{ url_for('list_laporan_saya') }}" class="btn btn-outline-secondary btn-rounded">Batal</a>
          </div>
        </form>
      </div>
    </div>
    """
    return render_page("Edit Laporan", inner, laporan=laporan)

@app.route("/laporan/hapus/<int:laporan_id>")
@login_required
@role_required("security")
def hapus_laporan(laporan_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        DELETE FROM laporan
        WHERE id=%s AND security_id=%s
    """, (laporan_id, session["user_id"]))
    conn.commit()
    cur.close()
    conn.close()
    flash("Laporan telah dihapus.", "info")
    return redirect(url_for("list_laporan_saya"))

# ============== LAPORAN: SUPERVISOR ==============

@app.route("/laporan")
@login_required
@role_required("supervisor")
def list_laporan_supervisor():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT l.*, u.username AS nama_security
        FROM laporan l
        JOIN users u ON u.id = l.security_id
        ORDER BY l.created_at DESC
    """)
    laporan = cur.fetchall()
    cur.close()
    conn.close()

    inner = """
    <div class="page-header">
      <h2>Semua Laporan</h2>
    </div>

    <div class="card">
      <div class="card-body table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>ID</th>
              <th>Tanggal</th>
              <th>Petugas</th>
              <th>Judul</th>
              <th>Tingkat</th>
              <th>Status Dibaca</th>
              <th>Dibuat</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            {% for row in laporan %}
            <tr>
              <td class="text-muted">#{{ row.id }}</td>
              <td>{{ row.tanggal }}</td>
              <td>{{ row.nama_security }}</td>
              <td>{{ row.judul }}</td>
              <td>
                {% if row.tingkat_perhatian == 'merah' %}
                  <span class="badge bg-danger badge-pill">Merah</span>
                {% elif row.tingkat_perhatian == 'kuning' %}
                  <span class="badge bg-warning text-dark badge-pill">Kuning</span>
                {% else %}
                  <span class="badge bg-success badge-pill">Hijau</span>
                {% endif %}
              </td>
              <td>
                {% if row.status_dibaca %}
                  <span class="badge bg-success badge-pill">Sudah dibaca</span>
                {% else %}
                  <span class="badge bg-secondary badge-pill">Belum dibaca</span>
                {% endif %}
              </td>
              <td><small class="text-muted">{{ row.created_at }}</small></td>
              <td>
                <a href="{{ url_for('detail_laporan', laporan_id=row.id) }}" class="btn btn-sm btn-outline-primary">
                  Detail & Feedback
                </a>
              </td>
            </tr>
            {% else %}
            <tr>
              <td colspan="8" class="text-center text-muted py-4">
                Belum ada laporan.
              </td>
            </tr>
            {% endfor %}
          </tbody>
        </table>
      </div>
    </div>
    """
    return render_page("Semua Laporan", inner, laporan=laporan)

@app.route("/laporan/detail/<int:laporan_id>", methods=["GET", "POST"])
@login_required
@role_required("supervisor")
def detail_laporan(laporan_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT l.*, u.username AS nama_security
        FROM laporan l
        JOIN users u ON u.id = l.security_id
        WHERE l.id=%s
    """, (laporan_id,))
    laporan = cur.fetchone()

    if not laporan:
        cur.close()
        conn.close()
        flash("Laporan tidak ditemukan.", "danger")
        return redirect(url_for("list_laporan_supervisor"))

    if request.method == "POST":
        feedback = request.form.get("feedback", "").strip()
        now = datetime.now()
        sql = """
            UPDATE laporan
            SET feedback=%s, supervisor_id=%s, waktu_feedback=%s
            WHERE id=%s
        """
        cur.execute(sql, (feedback, session["user_id"], now, laporan_id))
        conn.commit()
        flash("Feedback tersimpan.", "success")

    if laporan["status_dibaca"] == 0:
        now = datetime.now()
        cur.execute("""
            UPDATE laporan
            SET status_dibaca=1, supervisor_id=%s, waktu_dibaca=%s
            WHERE id=%s
        """, (session["user_id"], now, laporan_id))
        conn.commit()
        laporan["status_dibaca"] = 1
        laporan["waktu_dibaca"] = now

    cur.execute("""
        SELECT l.*, u.username AS nama_security
        FROM laporan l
        JOIN users u ON u.id = l.security_id
        WHERE l.id=%s
    """, (laporan_id,))
    laporan = cur.fetchone()

    cur.close()
    conn.close()

    inner = """
    <div class="page-header">
      <h2>Detail Laporan</h2>
    </div>

    <div class="card mb-4">
      <div class="card-body">
        <div class="mb-2">
          <span class="text-muted small">ID Laporan #{{ laporan.id }}</span>
        </div>
        <p><strong>Tanggal:</strong> {{ laporan.tanggal }}</p>
        <p><strong>Petugas:</strong> {{ laporan.nama_security }}</p>
        <p><strong>Judul:</strong> {{ laporan.judul }}</p>
        <p><strong>Detail:</strong><br>{{ laporan.detail }}</p>
        <p><strong>Catatan Khusus:</strong><br>{{ laporan.catatan_khusus or '-' }}</p>
        <p><strong>Tingkat Perhatian:</strong>
          {% if laporan.tingkat_perhatian == 'merah' %}
            <span class="badge bg-danger badge-pill">Merah (Bahaya/Kritis)</span>
          {% elif laporan.tingkat_perhatian == 'kuning' %}
            <span class="badge bg-warning text-dark badge-pill">Kuning (Perlu Perhatian)</span>
          {% else %}
            <span class="badge bg-success badge-pill">Hijau (Informasi)</span>
          {% endif %}
        </p>
        <p><strong>Status Dibaca:</strong>
          {% if laporan.status_dibaca %}
            Sudah dibaca supervisor
          {% else %}
            Belum dibaca
          {% endif %}
        </p>
      </div>
    </div>

    <div class="card">
      <div class="card-body">
        <h4 class="mb-3">Feedback Supervisor</h4>
        <form method="post">
          <div class="mb-3">
            <textarea name="feedback" class="form-control" rows="4">{{ laporan.feedback or '' }}</textarea>
          </div>
          <button class="btn btn-primary btn-rounded">Simpan Feedback</button>
          <a href="{{ url_for('list_laporan_supervisor') }}" class="btn btn-outline-secondary btn-rounded">Kembali</a>
        </form>
        {% if laporan.waktu_feedback %}
          <p class="mt-3"><small class="text-muted">
            Terakhir update feedback: {{ laporan.waktu_feedback }}
          </small></p>
        {% endif %}
      </div>
    </div>
    """
    return render_page("Detail Laporan", inner, laporan=laporan)

# ============== DASHBOARD ==============

@app.route("/dashboard")
@login_required
@role_required("supervisor")
def dashboard():
    today = date.today()
    start = request.args.get("start") or (today - timedelta(days=7)).isoformat()
    end = request.args.get("end") or today.isoformat()

    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT COUNT(*) AS total
        FROM laporan
        WHERE tanggal BETWEEN %s AND %s
    """, (start, end))
    total = cur.fetchone()["total"]

    cur.execute("""
        SELECT tingkat_perhatian, COUNT(*) AS jumlah
        FROM laporan
        WHERE tanggal BETWEEN %s AND %s
        GROUP BY tingkat_perhatian
    """, (start, end))
    per_tingkat = cur.fetchall()

    merah = kuning = hijau = 0
    for row in per_tingkat:
        if row["tingkat_perhatian"] == "merah":
            merah = row["jumlah"]
        elif row["tingkat_perhatian"] == "kuning":
            kuning = row["jumlah"]
        elif row["tingkat_perhatian"] == "hijau":
            hijau = row["jumlah"]

    cur.execute("""
        SELECT tanggal AS tgl_kejadian,
               DATE(created_at) AS tgl_buat,
               COUNT(*) AS jumlah
        FROM laporan
        WHERE tanggal BETWEEN %s AND %s
          AND DATE(created_at) <> tanggal
        GROUP BY tanggal, DATE(created_at)
        ORDER BY tgl_kejadian DESC
    """, (start, end))
    terlambat = cur.fetchall()

    cur.execute("""
        SELECT AVG(TIMESTAMPDIFF(MINUTE, created_at, waktu_dibaca)) AS avg_respon_menit
        FROM laporan
        WHERE waktu_dibaca IS NOT NULL
          AND tanggal BETWEEN %s AND %s
    """, (start, end))
    avg_respon = cur.fetchone()["avg_respon_menit"]

    cur.close()
    conn.close()

    inner = """
    <div class="page-header">
      <h2>Dashboard</h2>
    </div>

    <form method="get" class="row g-3 mb-4">
      <div class="col-md-3">
        <label class="form-label">Dari Tanggal</label>
        <input type="date" name="start" class="form-control" value="{{ start }}">
      </div>
      <div class="col-md-3">
        <label class="form-label">Sampai Tanggal</label>
        <input type="date" name="end" class="form-control" value="{{ end }}">
      </div>
      <div class="col-md-3 align-self-end">
        <button class="btn btn-primary btn-rounded">Terapkan</button>
      </div>
    </form>

    <div class="row mb-4 g-3">
      <div class="col-md-3">
        <div class="card text-white bg-primary">
          <div class="card-body">
            <h6 class="card-title">Total Laporan</h6>
            <p class="display-6 mb-0">{{ total }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card">
          <div class="card-body">
            <h6 class="card-title">Tingkat Perhatian</h6>
            <ul class="list-unstyled mb-0">
              <li>🔴 Merah (kritis): <strong>{{ merah }}</strong></li>
              <li>🟡 Kuning (perlu perhatian): <strong>{{ kuning }}</strong></li>
              <li>🟢 Hijau (informasi): <strong>{{ hijau }}</strong></li>
            </ul>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card">
          <div class="card-body">
            <h6 class="card-title">Rata-rata Waktu Respon</h6>
            <p class="mb-0">
              {% if avg_respon %}
                <strong>{{ avg_respon|round(1) }}</strong> menit
              {% else %}
                <span class="text-muted">Belum ada data</span>
              {% endif %}
            </p>
          </div>
        </div>
      </div>
    </div>

    <h4 class="mt-4 mb-3">Keterlambatan Pelaporan</h4>
    <p class="text-muted small">
      Laporan yang dibuat tidak pada hari yang sama dengan tanggal kejadian.
    </p>
    <div class="card">
      <div class="card-body p-0">
        <table class="table table-striped mb-0">
          <thead class="table-light">
            <tr>
              <th>Tanggal Kejadian</th>
              <th>Tanggal Dibuat</th>
              <th>Jumlah Laporan</th>
            </tr>
          </thead>
          <tbody>
            {% if terlambat %}
              {% for row in terlambat %}
              <tr>
                <td>{{ row.tgl_kejadian }}</td>
                <td>{{ row.tgl_buat }}</td>
                <td>{{ row.jumlah }}</td>
              </tr>
              {% endfor %}
            {% else %}
              <tr>
                <td colspan="3" class="text-center text-muted py-4">
                  Tidak ada laporan terlambat pada periode ini.
                </td>
              </tr>
            {% endif %}
          </tbody>
        </table>
      </div>
    </div>
    """
    return render_page("Dashboard", inner,
                       start=start, end=end,
                       total=total, merah=merah, kuning=kuning, hijau=hijau,
                       avg_respon=avg_respon, terlambat=terlambat)

if __name__ == "__main__":
    app.run(debug=True)
