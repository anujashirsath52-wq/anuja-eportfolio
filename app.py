import os, sqlite3, secrets
from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parent
load_dotenv(ROOT/".env")
DATA_DIR=Path(os.environ.get("DATA_DIR", str(ROOT/"instance")))
DB=DATA_DIR/"portfolio.db"
UPLOAD=DATA_DIR/"uploads"
app=Flask(__name__)
app.secret_key=os.environ.get("PORTFOLIO_SECRET") or "local-development-secret-change-before-deploying"
app.config["MAX_CONTENT_LENGTH"]=12*1024*1024

def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def init_db():
    DB.parent.mkdir(parents=True,exist_ok=True)
    UPLOAD.mkdir(parents=True,exist_ok=True)
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS admin(id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT);
        CREATE TABLE IF NOT EXISTS profile(id INTEGER PRIMARY KEY, name TEXT, headline TEXT, about TEXT, email TEXT, github TEXT, linkedin TEXT, photo TEXT, resume TEXT);
        CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,description TEXT,technologies TEXT,category TEXT,github TEXT,demo TEXT,image TEXT);
        CREATE TABLE IF NOT EXISTS certificates(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,issuer TEXT,issue_date TEXT,description TEXT,file TEXT);
        CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,category TEXT);
        CREATE TABLE IF NOT EXISTS education(id INTEGER PRIMARY KEY AUTOINCREMENT,qualification TEXT,institution TEXT,period TEXT);
        """)
        if not c.execute("SELECT id FROM admin WHERE id=1").fetchone():
            c.execute("INSERT INTO admin VALUES(1,?,?)",(os.getenv("ADMIN_USERNAME","admin"),generate_password_hash(os.getenv("ADMIN_PASSWORD","ChangeMe123!"))))
        c.execute("INSERT OR IGNORE INTO profile VALUES(1,'Anuja Shirsath','MCA Student | Aspiring IT Professional','I am an MCA student interested in technology, learning and building useful digital experiences.','','','','','')")

def logged(fn):
    @wraps(fn)
    def inner(*a,**k):
        if not session.get("admin"): return redirect(url_for("login"))
        return fn(*a,**k)
    return inner

def upload(file, folder, allowed):
    if not file or not file.filename: return ""
    ext=file.filename.rsplit(".",1)[-1].lower()
    if "." not in file.filename or ext not in allowed: raise ValueError("Unsupported file type.")
    name=f"{secure_filename(file.filename.rsplit('.',1)[0])[:35]}-{secrets.token_hex(5)}.{ext}"
    dest=UPLOAD/folder; dest.mkdir(parents=True,exist_ok=True); file.save(dest/name)
    return f"{folder}/{name}"

def remove(path):
    if path:
        f=(UPLOAD/path).resolve()
        if UPLOAD.resolve() in f.parents and f.is_file(): f.unlink()

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD, filename)

@app.route("/")
def home():
    with connect() as c:
        p=c.execute("SELECT * FROM profile WHERE id=1").fetchone()
        return render_template("index.html",p=p,projects=c.execute("SELECT * FROM projects ORDER BY id DESC").fetchall(),
          certs=c.execute("SELECT * FROM certificates ORDER BY id DESC").fetchall(),
          skills=c.execute("SELECT * FROM skills ORDER BY category").fetchall(),
          education=c.execute("SELECT * FROM education ORDER BY id DESC").fetchall())

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        with connect() as c: a=c.execute("SELECT * FROM admin WHERE id=1").fetchone()
        if a and request.form["username"]==a["username"] and check_password_hash(a["password_hash"],request.form["password"]):
            session["admin"]=True; return redirect(url_for("dashboard"))
        flash("Wrong username or password.")
    return render_template("login.html")

@app.route("/logout")
@logged
def logout(): session.clear(); return redirect(url_for("home"))

@app.route("/admin")
@logged
def dashboard():
    with connect() as c:
        counts=[c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("projects","certificates","skills")]
    return render_template("dashboard.html",counts=counts)

@app.route("/admin/projects")
@logged
def projects():
    with connect() as c: rows=c.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    return render_template("manage.html",rows=rows,kind="projects")

@app.route("/admin/projects/add",methods=["GET","POST"])
@app.route("/admin/projects/<int:id>/edit",methods=["GET","POST"])
@logged
def project_edit(id=None):
    with connect() as c: item=c.execute("SELECT * FROM projects WHERE id=?",(id,)).fetchone() if id else None
    if id and not item: abort(404)
    if request.method=="POST":
        try:
            image=item["image"] if item else ""
            if request.files.get("image") and request.files["image"].filename:
                new=upload(request.files["image"],"projects",{"png","jpg","jpeg","webp"}); remove(image); image=new
            v=(request.form["title"],request.form["description"],request.form.get("technologies",""),request.form.get("category",""),request.form.get("github",""),request.form.get("demo",""),image)
        except ValueError as e: flash(str(e)); return render_template("project_form.html",item=item)
        with connect() as c:
            if item: c.execute("UPDATE projects SET title=?,description=?,technologies=?,category=?,github=?,demo=?,image=? WHERE id=?",v+(id,))
            else: c.execute("INSERT INTO projects(title,description,technologies,category,github,demo,image) VALUES(?,?,?,?,?,?,?)",v)
        return redirect(url_for("projects"))
    return render_template("project_form.html",item=item)

@app.route("/admin/projects/<int:id>/delete",methods=["POST"])
@logged
def project_delete(id):
    with connect() as c:
        x=c.execute("SELECT image FROM projects WHERE id=?",(id,)).fetchone()
        if x: remove(x["image"]); c.execute("DELETE FROM projects WHERE id=?",(id,))
    return redirect(url_for("projects"))

@app.route("/admin/certificates")
@logged
def certificates():
    with connect() as c: rows=c.execute("SELECT * FROM certificates ORDER BY id DESC").fetchall()
    return render_template("manage.html",rows=rows,kind="certificates")

@app.route("/admin/certificates/add",methods=["GET","POST"])
@app.route("/admin/certificates/<int:id>/edit",methods=["GET","POST"])
@logged
def certificate_edit(id=None):
    with connect() as c: item=c.execute("SELECT * FROM certificates WHERE id=?",(id,)).fetchone() if id else None
    if id and not item: abort(404)
    if request.method=="POST":
        try:
            f=item["file"] if item else ""
            if request.files.get("file") and request.files["file"].filename:
                new=upload(request.files["file"],"certificates",{"png","jpg","jpeg","webp","pdf"}); remove(f); f=new
            if not f: raise ValueError("Please choose a certificate image or PDF.")
            v=(request.form["title"],request.form["issuer"],request.form.get("issue_date",""),request.form.get("description",""),f)
        except ValueError as e: flash(str(e)); return render_template("certificate_form.html",item=item)
        with connect() as c:
            if item: c.execute("UPDATE certificates SET title=?,issuer=?,issue_date=?,description=?,file=? WHERE id=?",v+(id,))
            else: c.execute("INSERT INTO certificates(title,issuer,issue_date,description,file) VALUES(?,?,?,?,?)",v)
        return redirect(url_for("certificates"))
    return render_template("certificate_form.html",item=item)

@app.route("/admin/certificates/<int:id>/delete",methods=["POST"])
@logged
def certificate_delete(id):
    with connect() as c:
        x=c.execute("SELECT file FROM certificates WHERE id=?",(id,)).fetchone()
        if x: remove(x["file"]); c.execute("DELETE FROM certificates WHERE id=?",(id,))
    return redirect(url_for("certificates"))

@app.route("/admin/profile",methods=["GET","POST"])
@logged
def profile_edit():
    with connect() as c: p=c.execute("SELECT * FROM profile WHERE id=1").fetchone()
    if request.method=="POST":
        photo,resume=p["photo"],p["resume"]
        try:
            if request.files.get("photo") and request.files["photo"].filename:
                n=upload(request.files["photo"],"profile",{"png","jpg","jpeg","webp"}); remove(photo); photo=n
            if request.files.get("resume") and request.files["resume"].filename:
                n=upload(request.files["resume"],"resume",{"pdf"}); remove(resume); resume=n
        except ValueError as e: flash(str(e)); return render_template("profile_form.html",p=p)
        with connect() as c:
            c.execute("UPDATE profile SET name=?,headline=?,about=?,email=?,github=?,linkedin=?,photo=?,resume=? WHERE id=1",
             (request.form["name"],request.form["headline"],request.form["about"],request.form.get("email",""),request.form.get("github",""),request.form.get("linkedin",""),photo,resume))
        return redirect(url_for("dashboard"))
    return render_template("profile_form.html",p=p)

@app.route("/admin/skills",methods=["GET","POST"])
@logged
def skills():
    with connect() as c:
        if request.method=="POST": c.execute("INSERT INTO skills(name,category) VALUES(?,?)",(request.form["name"],request.form.get("category","")))
        rows=c.execute("SELECT * FROM skills").fetchall()
    return render_template("skills.html",rows=rows)

@app.route("/admin/skills/<int:id>/delete",methods=["POST"])
@logged
def skill_delete(id):
    with connect() as c: c.execute("DELETE FROM skills WHERE id=?",(id,))
    return redirect(url_for("skills"))

@app.route("/admin/education",methods=["GET","POST"])
@logged
def education():
    with connect() as c:
        if request.method=="POST": c.execute("INSERT INTO education(qualification,institution,period) VALUES(?,?,?)",(request.form["qualification"],request.form["institution"],request.form.get("period","")))
        rows=c.execute("SELECT * FROM education").fetchall()
    return render_template("education.html",rows=rows)

@app.route("/admin/education/<int:id>/delete",methods=["POST"])
@logged
def education_delete(id):
    with connect() as c: c.execute("DELETE FROM education WHERE id=?",(id,))
    return redirect(url_for("education"))

# Initialize tables for both local runs and production WSGI servers (Gunicorn).
init_db()

if __name__=="__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
