from fastapi import FastAPI
from fastapi.responses import FileResponse
from xhtml2pdf import pisa
import uuid
import os

app = FastAPI()

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.get("/")
def home():
    return {"status": "API is running"}

def html_to_pdf(html_content, output_path):
    with open(output_path, "wb") as f:
        pisa.CreatePDF(html_content, dest=f)

@app.post("/generate-pdf")
def generate_pdf(payload: dict):
    title = payload.get("title", "PDF Document")
    text = payload.get("text", "")
    json_data = payload.get("json_data", [])

    # Build HTML manually (simple & safe)
    rows = ""
    if json_data:
        headers = json_data[0].keys()
        rows += "<tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr>"
        for row in json_data:
            rows += "<tr>" + "".join(f"<td>{v}</td>" for v in row.values()) + "</tr>"

    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial; margin: 40px; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ border: 1px solid black; padding: 8px; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>{title}</h1>
        <p>{text}</p>
        <table>{rows}</table>
    </body>
    </html>
    """

    file_id = str(uuid.uuid4())
    pdf_path = f"{OUTPUT_DIR}/{file_id}.pdf"

    html_to_pdf(html, pdf_path)

    return FileResponse(
        pdf_path,
        media_type="application/pdf",
        filename="document.pdf"
    )
