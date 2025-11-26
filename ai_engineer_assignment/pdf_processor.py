from typing import List
from pypdf import PdfReader
try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter


class PDFProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        try:
            reader = PdfReader(pdf_path)
            text = ""

            for page in reader.pages:
                text += page.extract_text() + "\n"

            return text
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

    def split_text_into_chunks(self, text: str) -> List[str]:
        chunks = self.text_splitter.split_text(text)
        return chunks

    def process_pdf(self, pdf_path: str) -> List[str]:
        text = self.extract_text_from_pdf(pdf_path)
        chunks = self.split_text_into_chunks(text)
        return chunks
