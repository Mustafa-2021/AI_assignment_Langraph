import pytest
from unittest.mock import Mock, patch, MagicMock
from pdf_processor import PDFProcessor


class TestPDFProcessor:
    def setup_method(self):
        self.processor = PDFProcessor(chunk_size=100, chunk_overlap=20)

    def test_split_text_into_chunks(self):
        text = "This is a test. " * 50

        chunks = self.processor.split_text_into_chunks(text)

        assert len(chunks) > 1
        assert all(isinstance(chunk, str) for chunk in chunks)

    @patch('pdf_processor.PdfReader')
    def test_extract_text_from_pdf_success(self, mock_reader):
        mock_page1 = Mock()
        mock_page1.extract_text.return_value = "Page 1 content"

        mock_page2 = Mock()
        mock_page2.extract_text.return_value = "Page 2 content"

        mock_pdf = Mock()
        mock_pdf.pages = [mock_page1, mock_page2]
        mock_reader.return_value = mock_pdf

        result = self.processor.extract_text_from_pdf("test.pdf")

        assert "Page 1 content" in result
        assert "Page 2 content" in result

    @patch('pdf_processor.PdfReader')
    def test_extract_text_from_pdf_error(self, mock_reader):
        mock_reader.side_effect = Exception("Invalid PDF")

        with pytest.raises(Exception) as exc_info:
            self.processor.extract_text_from_pdf("invalid.pdf")

        assert "Error extracting text from PDF" in str(exc_info.value)

    @patch('pdf_processor.PdfReader')
    def test_process_pdf(self, mock_reader):
        mock_page = Mock()
        mock_page.extract_text.return_value = "Test content. " * 30

        mock_pdf = Mock()
        mock_pdf.pages = [mock_page]
        mock_reader.return_value = mock_pdf

        chunks = self.processor.process_pdf("test.pdf")

        assert len(chunks) > 0
        assert all(isinstance(chunk, str) for chunk in chunks)
