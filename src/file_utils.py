import base64
from io import BytesIO
from typing import Dict, Any

from googleapiclient.http import MediaIoBaseDownload
from PyPDF2 import PdfReader


def download_file_content(drive_service, file_id: str, mime_type: str) -> bytes:
    request = drive_service.files().get_media(fileId=file_id)
    buffer = BytesIO()
    downloader = MediaIoBaseDownload(buffer, request)

    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buffer.getvalue()


def read_file_content(drive_service, file_id: str) -> Dict[str, Any]:
    file = drive_service.files().get(fileId=file_id, fields="mimeType").execute()
    mime_type = file.get("mimeType", "application/octet-stream")

    # Handle Google Docs/Sheets/Slides by export
    if mime_type.startswith("application/vnd.google-apps"):
        if mime_type == "application/vnd.google-apps.document":
            export_mime = "text/plain"
        ## We are skipping spreadsheet for now, there is an issue as claude keeps getting confused
        # elif mime_type == "application/vnd.google-apps.spreadsheet":
        #     export_mime = "text/csv"
        elif mime_type == "application/vnd.google-apps.presentation":
            export_mime = "text/plain"
        elif mime_type == "application/vnd.google-apps.drawing":
            export_mime = "image/png"
        else:
            export_mime = "text/plain"

        data = drive_service.files().export(fileId=file_id, mimeType=export_mime).execute()
        return {"mimeType": export_mime, "content": data}
    raw_content = download_file_content(drive_service, file_id, mime_type)

    if mime_type.startswith("text/") or mime_type == "application/json":
        return {"mimeType": mime_type, "content": raw_content.decode("utf-8")}

    if mime_type == "application/pdf":
        try:
            pdf_reader = PdfReader(BytesIO(raw_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() or ""
            return {"mimeType": mime_type, "content": text}
        except Exception as e:
            return {"mimeType": mime_type, "content": f"Failed to extract text from PDF: {e}"}

    # Fallback: base64 encode
    return {"mimeType": mime_type, "content": base64.b64encode(raw_content).decode("utf-8")}
