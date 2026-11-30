from pathlib import Path
from uuid import uuid4
import shutil

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.ingestion_service import ingest_pdf

from app.services.vector_service import get_document_stats

router = APIRouter()

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

@router.post("/documents/upload")
def upload_document(file: UploadFile = File(...)):
    if not file.filename: 
        raise HTTPException(
            status_code = 400,
            detail = "Filename is required"
        )
    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code = 400,
            detail = "Only PDF files are supported"
        )
    
    file_header = file.file.read(5)
    file.file.seek(0)
    
    if file_header != b"%PDF-":
        raise HTTPException(
            status_code = 400,
            detail = "Invalid PDF file"
        )
        
    DATA_DIR.mkdir(parents = True, exist_ok = True)
    
    filename = f"{uuid4().hex}_{Path(file.filename).name}"
    destination = DATA_DIR / filename
    
    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        result = ingest_pdf(str(destination))
        
        return {
            "message": "Document uploaded and processed successfully",
            **result
        }
    
    except Exception as error:
        if destination.exists():
            destination.unlink()
        
        raise HTTPException(
            status_code = 500,
            detail = "Unable to process the upload document"
        ) from error
        
@router.get("/documents")
def list_documents():
    try:
        documents = get_document_stats()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve documents"
        ) from error