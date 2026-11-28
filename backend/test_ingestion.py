
from pathlib import Path
from app.services.ingestion_service import ingest_pdf

DATA_DIR = Path("data")

pdf_files = list(DATA_DIR.glob("*.pdf"))

if not pdf_files:
    print("No PDF files found in the data directory.")
else:
    for pdf_file in pdf_files:
        print(f"\nIngesting: {pdf_file.name}")

        try:
            result = ingest_pdf(str(pdf_file))
            print("Ingestion completed!")
            print(result)
        except Exception as error:
            print(f"Ingestion failed: {error}")
