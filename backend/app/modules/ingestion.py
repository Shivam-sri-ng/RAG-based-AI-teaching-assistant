import os
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path
from pypdf import PdfReader


def clean_text(text: str) -> str:
    """
    Cleans extracted text by normalizing whitespace, stripping trailing/leading spaces,
    and removing repeated line breaks.
    """
    if not text:
        return ""
    # Replace multiple spaces/tabs with single space
    text = re.sub(r"[ \t]+", " ", text)
    # Replace more than 2 consecutive newlines with 2 newlines
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def parse_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    Extracts text page-by-page from a PDF file.
    Returns a list of dicts: [{"page_number": int, "text": str}]
    """
    reader = PdfReader(file_path)
    pages = []
    
    for idx, page in enumerate(reader.pages):
        page_num = idx + 1
        raw_text = page.extract_text() or ""
        cleaned = clean_text(raw_text)
        if cleaned:
            pages.append({
                "page_number": page_num,
                "text": cleaned
            })
            
    return pages


def parse_text_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Parses plain text / markdown file. Treats sections or entire file as page 1.
    """
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
        
    cleaned = clean_text(content)
    # If text is very long, divide into virtual pages of ~3000 chars
    page_size = 3000
    if len(cleaned) <= page_size:
        return [{"page_number": 1, "text": cleaned}]
    
    pages = []
    paragraphs = cleaned.split("\n\n")
    current_page = []
    current_len = 0
    page_num = 1
    
    for p in paragraphs:
        current_page.append(p)
        current_len += len(p)
        if current_len >= page_size:
            pages.append({"page_number": page_num, "text": "\n\n".join(current_page)})
            page_num += 1
            current_page = []
            current_len = 0
            
    if current_page:
        pages.append({"page_number": page_num, "text": "\n\n".join(current_page)})
        
    return pages


def ingest_document(file_path: str) -> Tuple[int, List[Dict[str, Any]]]:
    """
    Validates and ingests a document.
    Returns (total_pages, list_of_pages)
    """
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        pages = parse_pdf(file_path)
    elif ext in [".txt", ".md"]:
        pages = parse_text_file(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}. Only PDF and TXT/MD are supported.")
        
    total_pages = len(pages) if pages else 1
    return total_pages, pages
