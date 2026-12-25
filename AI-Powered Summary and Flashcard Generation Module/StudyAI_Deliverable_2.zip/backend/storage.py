"""Firestore-first storage with a local JSON fallback for development."""
import json
import os
import uuid
from datetime import datetime, timezone
from threading import Lock

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "materials.json")
_lock = Lock()
_firestore = None
_firestore_checked = False

def _get_firestore():
    global _firestore, _firestore_checked
    if _firestore_checked:
        return _firestore
    _firestore_checked = True
    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not credentials_path:
        return None
    try:
        import firebase_admin
        from firebase_admin import credentials, firestore
        if not firebase_admin._apps:
            firebase_admin.initialize_app(credentials.Certificate(credentials_path))
        _firestore = firestore.client()
    except Exception:
        # Keep local development usable if Firebase credentials/configuration fail.
        _firestore = None
    return _firestore

def _read_local():
    if not os.path.exists(JSON_PATH):
        return []
    try:
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def _write_local(items):
    temp_path = JSON_PATH + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(temp_path, JSON_PATH)

def save_material(data):
    now = datetime.now(timezone.utc).isoformat()
    item = {
        "material_id": "MAT-" + uuid.uuid4().hex[:10].upper(),
        **data,
        "created_at": now
    }
    db = _get_firestore()
    if db is not None:
        try:
            db.collection("study_materials").document(item["material_id"]).set(item)
            item["storage"] = "firestore"
            return item
        except Exception:
            # Fall back to local JSON if Firestore is temporarily unavailable.
            pass
    with _lock:
        items = _read_local()
        items.append(item)
        _write_local(items)
    item["storage"] = "local_json"
    return item

def list_materials():
    db = _get_firestore()
    if db is not None:
        try:
            docs = db.collection("study_materials").stream()
            return [doc.to_dict() for doc in docs]
        except Exception:
            pass
    with _lock:
        return list(reversed(_read_local()))

def get_material(material_id):
    db = _get_firestore()
    if db is not None:
        try:
            doc = db.collection("study_materials").document(material_id).get()
            if doc.exists:
                return doc.to_dict()
        except Exception:
            pass
    with _lock:
        return next((x for x in _read_local() if x.get("material_id") == material_id), None)

def delete_material(material_id):
    db = _get_firestore()
    if db is not None:
        try:
            ref = db.collection("study_materials").document(material_id)
            if ref.get().exists:
                ref.delete()
                return True
        except Exception:
            pass
    with _lock:
        items = _read_local()
        updated = [x for x in items if x.get("material_id") != material_id]
        if len(updated) == len(items):
            return False
        _write_local(updated)
        return True

def update_material(material_id, updates):
    """Update generated learning content for an existing material."""
    db = _get_firestore()
    if db is not None:
        try:
            ref = db.collection("study_materials").document(material_id)
            if ref.get().exists:
                ref.update(updates)
                return True
        except Exception:
            pass
    with _lock:
        items = _read_local()
        for item in items:
            if item.get("material_id") == material_id:
                item.update(updates)
                _write_local(items)
                return True
    return False
