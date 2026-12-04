"""Initialisation idempotente : base, tables, données, compte administrateur.
Usage : python seed.py            (utilise DATABASE_URL du fichier .env)
        python seed.py --export   (régénère data.sql)"""
import secrets
import sys
from werkzeug.security import generate_password_hash

from config import Config, BASE_DIR
from app.models.db import Database, mysql_connect, parse_mysql, schema_statements
from seed_data import DOMAINS, BRANDS, PRODUCTS

FIELDS = ["slug", "name", "category", "dna_type", "reference", "description", "price", "old_price", "sizes",
          "avatar_slot", "official_url", "source_note", "status_note"]


def create_database(url):
    if url.startswith("sqlite:"):
        return
    conn = mysql_connect(url, with_db=False)
    name = parse_mysql(url)["database"]
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    conn.commit()
    conn.close()


def seed(url, admin_email=None, admin_password=None):
    """N'insère que ce qui manque : les modifications faites dans l'administration sont conservées."""
    create_database(url)
    db = Database(url)
    for stmt in schema_statements(db.is_sqlite):
        if not stmt.startswith(("CREATE DATABASE", "USE ")):
            db.execute(stmt)

    def ensure(table, key, data):
        row = db.one(f"SELECT id FROM {table} WHERE {key}=?", [data[key]])
        return (row["id"], False) if row else (db.insert(table, data), True)

    dom = {s: ensure("domains", "slug", dict(slug=s, name=n, description=d))[0] for s, n, d in DOMAINS}
    bra = {s: ensure("brands", "slug", dict(slug=s, name=n, domain_id=dom[d], description=t))[0] for s, n, d, t in BRANDS}
    for p in PRODUCTS:
        pid, new = ensure("products", "slug", {**{k: p[k] for k in FIELDS}, "brand_id": bra[p["brand"]]})
        if new:
            for label, value in p["specs"].items():
                db.insert("product_specifications", dict(product_id=pid, label=label, value=value))
            for v in p["variants"]:
                db.insert("product_variants", dict(product_id=pid, **v))
    created = None
    if admin_email and not db.one("SELECT id FROM users WHERE is_admin=1"):
        password = admin_password or secrets.token_urlsafe(9)
        db.insert("users", dict(first_name="Admin", last_name="Kinetra", email=admin_email.lower(),
                                password_hash=generate_password_hash(password), is_admin=1))
        created = (admin_email.lower(), password)
    db.commit()
    db.close()
    return created


def export_sql():
    def q(v):
        if v is None:
            return "NULL"
        if isinstance(v, (int, float)):
            return str(v)
        return "'" + v.replace("\\", "\\\\").replace("'", "''") + "'"

    def ins(table, data):
        return f"INSERT IGNORE INTO {table} ({', '.join(data)}) VALUES ({', '.join(map(q, data.values()))});"

    out = ["-- Données initiales (généré par : python seed.py --export). Importer après schema.sql.", "USE sport;"]
    dom, bra = {}, {}
    for i, (s, n, d) in enumerate(DOMAINS, 1):
        dom[s] = i
        out.append(ins("domains", dict(id=i, slug=s, name=n, description=d)))
    for i, (s, n, d, t) in enumerate(BRANDS, 1):
        bra[s] = i
        out.append(ins("brands", dict(id=i, slug=s, name=n, domain_id=dom[d], description=t)))
    vid = sid = 0
    for i, p in enumerate(PRODUCTS, 1):
        out.append(ins("products", dict(id=i, brand_id=bra[p["brand"]], **{k: p[k] for k in FIELDS})))
        for label, value in p["specs"].items():
            sid += 1
            out.append(ins("product_specifications", dict(id=sid, product_id=i, label=label, value=value)))
        for v in p["variants"]:
            vid += 1
            out.append(ins("product_variants", dict(id=vid, product_id=i, **v)))
    (BASE_DIR / "data.sql").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if "--export" in sys.argv:
        export_sql()
        sys.exit(print("data.sql généré."))
    try:
        created = seed(Config.DATABASE_URL, Config.ADMIN_EMAIL, Config.ADMIN_PASSWORD)
    except ModuleNotFoundError:
        sys.exit("ERREUR : dépendances absentes. Lancez install.bat.")
    except Exception as exc:
        sys.exit(f"ERREUR base de données : {exc}\n-> Vérifiez que MySQL est démarré dans XAMPP et la ligne DATABASE_URL du fichier .env.")
    print("Base initialisée : 3 domaines, 5 marques, 15 produits.")
    if created:
        text = f"Administrateur : {created[0]}\nMot de passe  : {created[1]}\n"
        (BASE_DIR / "admin_credentials.txt").write_text(text, encoding="utf-8")
        print(text + "(enregistré dans admin_credentials.txt)")
