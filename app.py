import json, os, re, secrets
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template as page, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash as hashpw, check_password_hash

try:  # .env file ho to uski settings load karo
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.add_template_filter(json.loads, "fromjson")
key = os.getenv("SECRET_KEY")
if not key and os.getenv("RENDER"): raise RuntimeError("Set SECRET_KEY")
app.config.update(SECRET_KEY=key or secrets.token_hex(32), SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.getenv("RENDER")),
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL") or "sqlite:///foodie.db")
db, login, _ = SQLAlchemy(app), LoginManager(app), CSRFProtect(app)
login.login_view = "signin"
STATUSES = ["Pending", "Confirmed", "Preparing", "Ready", "Delivered"]
C, S, I = db.Column, db.String, db.Integer

class User(UserMixin, db.Model):
    id=C(I, primary_key=True); name=C(S(80)); email=C(S(120), unique=True); password=C(S(255)); admin=C(db.Boolean, default=False)
class Dish(db.Model):
    id=C(I, primary_key=True); name=C(S(80)); category=C(S(40)); price=C(I); description=C(S(300)); image=C(S(500)); available=C(db.Boolean, default=True)
class Order(db.Model):
    id=C(I, primary_key=True); user_id=C(I); name=C(S(80)); phone=C(S(20)); mode=C(S(10)); address=C(S(300)); items=C(db.Text); total=C(I); status=C(S(20), default="Pending"); created=C(db.DateTime, default=datetime.utcnow)
class Reservation(db.Model):
    id=C(I, primary_key=True); name=C(S(80)); phone=C(S(20)); day=C(S(10)); time=C(S(5)); guests=C(I)
class Message(db.Model):
    id=C(I, primary_key=True); name=C(S(80)); email=C(S(120)); phone=C(S(20)); service=C(S(40)); subject=C(S(120)); message=C(db.Text)

@login.user_loader
def load(i): return db.session.get(User, int(i))
def field(k, n=300): return request.form.get(k, "").strip()[:n]
def phone_ok(p): return re.fullmatch(r"\+?[\d\s-]{10,15}", p)
def admin_only(f):
    @wraps(f)
    @login_required
    def inner(*a, **k):
        if not current_user.admin: abort(403)
        return f(*a, **k)
    return inner
def done(msg, to, cat="success"):
    flash(msg, cat); return redirect(url_for(to))

@app.route("/")
def home(): return page("index.html")
@app.route("/about")
def about(): return page("about.html")
@app.route("/menu")
def menu():
    return page("menu.html", dishes=Dish.query.order_by(Dish.category, Dish.id).all())
@app.route("/gallery")
def gallery(): return page("gallery.html", dishes=Dish.query.all())
@app.route("/faq")
def faq(): return page("faq.html")
@app.route("/cart")
def cart(): return page("cart.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        d = {k: field(k, 2000) for k in ("email","phone","service","subject","message")}
        name = field("fullName", 80)
        if not (name and d["service"] and d["message"] and re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", d["email"])):
            return done("Please fill all required fields correctly.", "contact", "danger")
        db.session.add(Message(name=name, **d)); db.session.commit()
        return done("Message sent successfully!", "contact")
    return page("contact.html")

@app.route("/reservation", methods=["GET", "POST"])
def reservation():
    if request.method == "POST":
        name, phone, day, time = (field(k, 80) for k in ("name","phone","day","time"))
        guests = request.form.get("guests", 0, type=int)
        try:
            d = date.fromisoformat(day); t = datetime.strptime(time, "%H:%M").hour
            opens, closes = (10, 22) if d.weekday() < 5 else (11, 23)
            ok = d >= date.today() and opens <= t < closes
        except ValueError: ok = False
        if not (ok and name and phone_ok(phone) and 1 <= guests <= 20):
            return done("Check phone, guests (1-20), date and opening hours.", "reservation", "danger")
        row = dict(name=name, phone=phone, day=day, time=time, guests=guests)
        if not Reservation.query.filter_by(**row).first():
            db.session.add(Reservation(**row)); db.session.commit()
        return done("Table request saved. We will call to confirm.", "reservation")
    return page("reservation.html", today=date.today().isoformat())

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    if request.method == "POST":
        if field("nonce") != session.pop("nonce", None):
            return done("This order form was already used or expired.", "cart", "danger")
        try:
            cart = {int(k): int(v) for k, v in json.loads(request.form["cart"]).items()}
            items = []
            for i, q in cart.items():
                d = db.session.get(Dish, i)
                if not (d and d.available and 1 <= q <= 20): raise ValueError
                items.append([d.name, q, d.price])
        except (ValueError, KeyError, AttributeError, TypeError, OverflowError): items = []
        name, phone, mode, address = field("name",80), field("phone",20), field("mode"), field("address")
        if not (items and name and phone_ok(phone) and mode in ("Delivery","Pickup") and (address or mode=="Pickup")):
            return done("Check your details and cart items.", "checkout", "danger")
        o = Order(user_id=current_user.id, name=name, phone=phone, mode=mode, address=address,
                  items=json.dumps(items), total=sum(q*p for _, q, p in items))
        db.session.add(o); db.session.commit()
        return redirect(url_for("confirmation", oid=o.id))
    session["nonce"] = secrets.token_hex(16)
    return page("checkout.html", nonce=session["nonce"])

@app.route("/order/<int:oid>")
@login_required
def confirmation(oid):
    o = db.get_or_404(Order, oid)
    if o.user_id != current_user.id: abort(404)
    return page("orders.html", orders=[o], placed=True)
@app.route("/orders")
@login_required
def orders():
    return page("orders.html", orders=Order.query.filter_by(user_id=current_user.id).order_by(Order.id.desc()).all())
@app.route("/profile")
@login_required
def profile(): return page("profile.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email, pw = field("name",80), field("email",120).lower(), request.form.get("password","")
        if not (name and "@" in email and len(pw) >= 8) or User.query.filter_by(email=email).first():
            return done("Use a new valid email and a password of 8+ characters.", "register", "danger")
        u = User(name=name, email=email, password=hashpw(pw)); db.session.add(u); db.session.commit()
        login_user(u); return done("Account created.", "menu")
    return page("auth.html", register=True)
@app.route("/login", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        u = User.query.filter_by(email=field("email",120).lower()).first()
        if not u or not check_password_hash(u.password, request.form.get("password","")):
            return done("Wrong email or password.", "signin", "danger")
        login_user(u); return done("Logged in.", "admin" if u.admin else "menu")
    return page("auth.html", register=False)
@app.route("/logout", methods=["POST"])
def signout():
    logout_user(); return done("Logged out.", "home")

@app.route("/admin")
@admin_only
def admin():
    q = lambda m: m.query.order_by(m.id.desc()).all()
    return page("admin.html", orders=q(Order), reservations=q(Reservation), messages=q(Message), dishes=q(Dish), statuses=STATUSES)
@app.route("/admin/order/<int:oid>", methods=["POST"])
@admin_only
def set_status(oid):
    o = db.get_or_404(Order, oid)
    if field("status") not in STATUSES: abort(400)
    o.status = field("status"); db.session.commit(); return done("Status updated.", "admin")
@app.route("/admin/dish", methods=["POST"])
@app.route("/admin/dish/<int:did>", methods=["POST"])
@admin_only
def save_dish(did=None):
    d = db.get_or_404(Dish, did) if did else Dish()
    if field("action") == "delete":
        db.session.delete(d); db.session.commit(); return done("Dish deleted.", "admin")
    price, image = request.form.get("price", 0, type=int), field("image",500)
    if not (field("name") and field("category") and 0 < price < 100000 and image.startswith("https://")):
        return done("Name, category, price and https image are required.", "admin", "danger")
    d.name, d.category, d.price, d.image = field("name",80), field("category",40), price, image
    d.description, d.available = field("description"), "available" in request.form
    db.session.add(d); db.session.commit(); return done("Dish saved.", "admin")

def setup():
    db.create_all()
    if not Dish.query.first():  # seed from the original menu markup
        for row in json.load(open(os.path.join(app.root_path, "seed.json"))): db.session.add(Dish(**row))
    email, pw = os.getenv("ADMIN_EMAIL","").lower(), os.getenv("ADMIN_PASSWORD","")
    if email and len(pw) >= 8 and not User.query.filter_by(email=email).first():
        db.session.add(User(name="Admin", email=email, password=hashpw(pw), admin=True))
    db.session.commit()
with app.app_context(): setup()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")