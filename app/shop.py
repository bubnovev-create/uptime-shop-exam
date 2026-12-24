"""Small read-only catalog. Availability depends on the assigned product in PostgreSQL."""
import os
from flask import Flask, Response, abort, jsonify, render_template, request
import psycopg

app = Flask(__name__)
VERSION = os.environ["RELEASE"]
SKU = os.environ["PRODUCT_SKU"]


def price():
    with psycopg.connect(host="/var/run/postgresql", dbname="shop", user="catalog",
                         connect_timeout=3, options="-c statement_timeout=2500") as conn:
        row = conn.execute("SELECT price_cents FROM public.products WHERE sku = %s", (SKU,)).fetchone()
    if row is None:
        abort(503)
    return row[0]


@app.errorhandler(psycopg.Error)
def unavailable(exc):
    return jsonify(status="unavailable"), 503


@app.after_request
def headers(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def index():
    cents = price()
    return render_template("index.html", sku=SKU, amount=f"{cents // 100},{cents % 100:02d}", version=VERSION)


@app.get("/health")
def health():
    price()
    return jsonify(status="ok", challenge=request.args.get("challenge", "")[:96], version=VERSION)


@app.get("/api/products/<sku>")
def lookup(sku):
    if sku != SKU:
        abort(404)
    return jsonify(sku=SKU, price_cents=price(), currency="RUB", version=VERSION)


@app.get("/metrics")
def metrics():
    price()
    return Response("shop_catalog_ready 1\n", mimetype="text/plain")
