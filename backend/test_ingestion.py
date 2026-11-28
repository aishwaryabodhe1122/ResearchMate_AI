from app.services.ingestion_service import ingest_pdf

result = ingest_pdf("data/sample.pdf")

print("\nIngestion completed!")
print(result)