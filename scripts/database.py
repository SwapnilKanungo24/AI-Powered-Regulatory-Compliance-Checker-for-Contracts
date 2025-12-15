from langchain_community.document_loaders import WebBaseLoader
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import json

CONFIG_FILE = "config/source_urls.json"

def load_urls():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("compliance_sources", [])


def scrape_webpages():
    urls = load_urls()
    if not urls:
        raise ValueError("No URLs found in source_urls.json")
    
    loader = WebBaseLoader(urls)
    docs = loader.load()
    combined_text = "\n\n".join([doc.page_content for doc in docs])
    return combined_text


def save_to_pdf(text, filename="scraped_data.pdf"):
    pdf = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    text_object = pdf.beginText(50, height - 50)
    text_object.setFont("Times-Roman", 10)

    for line in text.split("\n"):
        text_object.textLine(line)
        if text_object.getY() < 50:  # New page if space runs out
            pdf.drawText(text_object)
            pdf.showPage()
            text_object = pdf.beginText(50, height - 50)
            text_object.setFont("Times-Roman", 10)

    pdf.drawText(text_object)
    pdf.save()
    print(f"✅ PDF saved successfully as '{filename}'")


if __name__ == "__main__":
    print("🔍 Scraping compliance webpages...")
    text_data = scrape_webpages()
    print("📄 Saving scraped content into PDF...")
    save_to_pdf(text_data)
    print("✅ All done! PDF created with compliance information.")
