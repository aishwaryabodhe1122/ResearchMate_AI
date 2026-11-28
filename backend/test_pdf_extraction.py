from app.services.pdf_service import extract_text_from_pdf

pdf_path = 'data/sample.pdf'

pages = extract_text_from_pdf(pdf_path)

for page in pages:
    print(f"\nPage: {page['page']}")
    print(page['text'][:500])