from flask import Flask, render_template, request, send_file, jsonify
from pypdf import PdfReader, PdfWriter
import io

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/merge", methods=["POST"])
def merge_pdfs():
    files = [f for f in request.files.getlist("files") if f.filename]
    if len(files) < 2:
        return jsonify({"error": "Please choose at least two PDF files."}), 400

    writer = PdfWriter()
    try:
        for f in files:
            reader = PdfReader(f.stream)
            for page in reader.pages:
                writer.add_page(page)
    except Exception:
        return jsonify({"error": "One of the files could not be read as a PDF."}), 400

    buffer = io.BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    return send_file(buffer, mimetype="application/pdf",
                     as_attachment=True, download_name="merged.pdf")

def parse_pages(text, total):
    pages = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            pages.extend(range(int(a), int(b) + 1))
        else:
            pages.append(int(part))
    return [p for p in pages if 1 <= p <= total]

@app.route("/api/extract", methods=["POST"])
def extract_pages():
    f = request.files.get("file")
    pages_text = request.form.get("pages", "").strip()
    if not f or not f.filename:
        return jsonify({"error": "Please choose a PDF file."}), 400
    if not pages_text:
        return jsonify({"error": "Please enter the pages, for example 1-3,5."}), 400

    try:
        reader = PdfReader(f.stream)
        selected = parse_pages(pages_text, len(reader.pages))
    except Exception:
        return jsonify({"error": "Could not read this PDF or page numbers."}), 400

    if not selected:
        return jsonify({"error": "No valid pages were selected."}), 400

    writer = PdfWriter()
    for p in selected:
        writer.add_page(reader.pages[p - 1])

    buffer = io.BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    return send_file(buffer, mimetype="application/pdf",
                     as_attachment=True, download_name="extracted-pages.pdf")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)