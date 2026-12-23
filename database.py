import streamlit as st
from sqlalchemy import text


def _get_conn():
    return st.connection("postgresql", type="sql")


def init_db():
    conn = _get_conn()
    with conn.engine.begin() as s:
        s.execute(
            text("""
                CREATE TABLE IF NOT EXISTS laptops (
                    id SERIAL PRIMARY KEY,
                    asset_tag TEXT UNIQUE NOT NULL,
                    brand TEXT NOT NULL,
                    model TEXT NOT NULL,
                    serial_number TEXT UNIQUE NOT NULL,
                    assigned_to TEXT,
                    status TEXT NOT NULL,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        )


def init_proof_table():
    conn = _get_conn()
    with conn.engine.begin() as s:
        s.execute(
            text("""
                CREATE TABLE IF NOT EXISTS asset_proof_logs (
                    id SERIAL PRIMARY KEY,
                    receipt_code TEXT UNIQUE NOT NULL,
                    asset_tag TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    condition_check TEXT NOT NULL,
                    accessories_ok TEXT NOT NULL,
                    actor_name TEXT NOT NULL,
                    timestamp_paris TEXT NOT NULL,
                    timestamp_utc TEXT NOT NULL,
                    proof_hash TEXT NOT NULL
                )
            """)
        )


def add_laptop(asset_tag, brand, model, serial_number, assigned_to, status):
    conn = _get_conn()
    with conn.engine.begin() as s:
        s.execute(
            text("""
                INSERT INTO laptops (asset_tag, brand, model, serial_number, assigned_to, status)
                VALUES (:asset_tag, :brand, :model, :serial_number, :assigned_to, :status)
            """),
            {
                "asset_tag": asset_tag.strip(),
                "brand": brand.strip(),
                "model": model.strip(),
                "serial_number": serial_number.strip(),
                "assigned_to": (assigned_to or "").strip(),
                "status": status,
            },
        )


def get_all_laptops():
    conn = _get_conn()
    df = conn.query(
        "SELECT * FROM laptops ORDER BY updated_at DESC, id DESC",
        ttl=0,
    )
    return df.to_dict(orient="records")


def get_laptop_by_tag(asset_tag):
    conn = _get_conn()
    df = conn.query(
        "SELECT * FROM laptops WHERE LOWER(asset_tag) = LOWER(:asset_tag)",
        params={"asset_tag": asset_tag.strip()},
        ttl=0,
    )
    records = df.to_dict(orient="records")
    return records[0] if records else None


def update_laptop_status(asset_tag, new_status, assigned_to):
    conn = _get_conn()
    with conn.engine.begin() as s:
        s.execute(
            text("""
                UPDATE laptops
                SET status = :status, assigned_to = :assigned_to, updated_at = CURRENT_TIMESTAMP
                WHERE LOWER(asset_tag) = LOWER(:asset_tag)
            """),
            {
                "status": new_status,
                "assigned_to": (assigned_to or "").strip(),
                "asset_tag": asset_tag.strip(),
            },
        )


def save_proof_log(
    receipt_code,
    asset_tag,
    action_type,
    condition_check,
    accessories_ok,
    actor_name,
    ts_paris,
    ts_utc,
    proof_hash,
):
    conn = _get_conn()
    with conn.engine.begin() as s:
        s.execute(
            text("""
                INSERT INTO asset_proof_logs (
                    receipt_code, asset_tag, action_type, condition_check,
                    accessories_ok, actor_name, timestamp_paris, timestamp_utc, proof_hash
                ) VALUES (
                    :receipt_code, :asset_tag, :action_type, :condition_check,
                    :accessories_ok, :actor_name, :timestamp_paris, :timestamp_utc, :proof_hash
                )
            """),
            {
                "receipt_code": receipt_code,
                "asset_tag": asset_tag.strip(),
                "action_type": action_type,
                "condition_check": condition_check,
                "accessories_ok": accessories_ok,
                "actor_name": actor_name.strip(),
                "timestamp_paris": ts_paris,
                "timestamp_utc": ts_utc,
                "proof_hash": proof_hash,
            },
        )


def get_all_proofs():
    conn = _get_conn()
    df = conn.query(
        "SELECT * FROM asset_proof_logs ORDER BY id DESC",
        ttl=0,
    )
    return df.to_dict(orient="records")
