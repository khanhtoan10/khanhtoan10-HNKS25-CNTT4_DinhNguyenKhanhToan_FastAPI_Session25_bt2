import uuid
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status

app = FastAPI()

UPLOAD_FOLDER = Path("storage/documents")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".ppt", ".pptx"}
ALLOWED_DOCUMENT_TYPES = {"lecture", "assignment", "reference"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    if not title.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên tài liệu không được để trống",
        )

    course_code_clean = course_code.strip().upper()

    # 4. Kiểm tra loại tài liệu hợp lệ
    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Loại tài liệu không hợp lệ",
        )

    file_ext = Path(document.filename).suffix.lower()

    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Định dạng file không được phép",
        )

    content = await document.read()

    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File không được rỗng",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File không được vượt quá 10 MB",
        )

    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_FOLDER / unique_filename

    with open(file_path, "wb") as output_file:
        output_file.write(content)

    return {
        "success": True,
        "data": {
            "title": title.strip(),
            "course_code": course_code_clean,
            "document_type": document_type,
            "description": description,
            "original_filename": document.filename,
            "stored_filename": unique_filename,
            "file_path": str(file_path),
        },
    }
