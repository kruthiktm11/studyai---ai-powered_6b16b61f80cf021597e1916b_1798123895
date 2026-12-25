import os
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
from extract import extract_text
from storage import save_material, list_materials, get_material, delete_material, update_material
from generation import generate_learning_content

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB

app = Flask(__name__, static_folder="../frontend", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
CORS(app)

def error(message, status=400):
    return jsonify({"success": False, "error": message}), status

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.get("/")
def home():
    return send_from_directory(app.static_folder, "index.html")

@app.get("/api/health")
def health():
    return jsonify({"success": True, "service": "StudyAI Material API", "status": "running"})

@app.post("/api/materials")
def create_material():
    title = (request.form.get("title") or "").strip()
    subject = (request.form.get("subject") or "").strip()
    pasted_text = (request.form.get("text") or "").strip()
    uploaded = request.files.get("file")

    if not title:
        title = (uploaded.filename.rsplit(".", 1)[0] if uploaded else "Pasted Notes").strip()
    if not subject:
        return error("Please provide a subject or topic.")
    if not uploaded and not pasted_text:
        return error("Upload a PDF, DOCX or TXT file, or paste study text.")

    source_type = "pasted_text"
    original_filename = None
    extracted = pasted_text

    if uploaded and uploaded.filename:
        if not allowed_file(uploaded.filename):
            return error("Unsupported file type. Allowed formats: PDF, DOCX and TXT.")
        original_filename = secure_filename(uploaded.filename)
        ext = original_filename.rsplit(".", 1)[1].lower()
        temp_path = os.path.join(UPLOAD_DIR, original_filename)
        # Avoid overwriting a previous upload with the same filename.
        import uuid
        temp_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4().hex}_{original_filename}")
        uploaded.save(temp_path)
        try:
            extracted = extract_text(temp_path, ext)
            source_type = ext
        except ValueError as exc:
            return error(str(exc))
        except Exception:
            app.logger.exception("Text extraction failed")
            return error("Could not read this file. Please check that it is not corrupted.")
        finally:
            try:
                os.remove(temp_path)
            except OSError:
                pass

    extracted = extracted.strip()
    if len(extracted) < 10:
        return error("No readable study text found. Please upload a non-empty document or paste at least 10 characters.")
    if len(extracted) > 500_000:
        return error("Extracted content is too large. Please split the material into smaller files.")

    material = {
        "title": title[:120],
        "subject": subject[:80],
        "content": extracted,
        "source_type": source_type,
        "original_filename": original_filename
    }
    saved = save_material(material)
    return jsonify({"success": True, "message": "Study material processed and saved.", "material": saved}), 201

@app.get("/api/materials")
def materials():
    return jsonify({"success": True, "materials": list_materials()})

@app.get("/api/materials/<material_id>")
def material_detail(material_id):
    item = get_material(material_id)
    if not item:
        return error("Material not found.", 404)
    return jsonify({"success": True, "material": item})

@app.post("/api/materials/<material_id>/generate")
def generate_for_material(material_id):
    item = get_material(material_id)
    if not item:
        return error("Material not found. Upload or save the study material first.", 404)
    content = (item.get("content") or "").strip()
    if len(content) < 10:
        return error("This material does not contain enough readable text to generate study content.")
    payload = request.get_json(silent=True) or {}
    difficulty = payload.get("difficulty", "Intermediate")
    count = payload.get("flashcard_count", 10)
    try:
        generated = generate_learning_content(content, difficulty, count)
    except RuntimeError as exc:
        return error(str(exc), 502)
    except Exception:
        app.logger.exception("Study content generation failed")
        return error("Could not generate study content. Check your internet connection and Groq API configuration.", 502)
    generated["generated_at"] = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
    update_material(material_id, {"learning_content": generated})
    return jsonify({"success": True, "material_id": material_id, "learning_content": generated})

@app.delete("/api/materials/<material_id>")
def remove_material(material_id):
    if not delete_material(material_id):
        return error("Material not found.", 404)
    return jsonify({"success": True, "message": "Material deleted."})

@app.errorhandler(RequestEntityTooLarge)
def too_large(_):
    return error("File exceeds the 10 MB upload limit.", 413)

@app.errorhandler(404)
def not_found(_):
    return error("API endpoint not found.", 404)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG") == "1")
