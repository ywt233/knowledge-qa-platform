"""
文档解析服务
"""
from loguru import logger


class DocumentParser:
    """统一文档解析器"""

    async def parse(self, file_path: str, file_type: str) -> list[dict]:
        """
        解析文档为段落列表
        Returns: [{"content": "...", "metadata": {...}}, ...]
        """
        parser_map = {
            ".pdf": self._parse_pdf,
            ".docx": self._parse_docx,
            ".xlsx": self._parse_excel,
            ".md": self._parse_markdown,
            ".txt": self._parse_text,
            ".html": self._parse_html,
        }
        parser = parser_map.get(file_type, self._parse_text)
        return await parser(file_path)

    async def _parse_pdf(self, file_path: str) -> list[dict]:
        """PDF 解析 (PyMuPDF + MinerU)"""
        pass

    async def _parse_docx(self, file_path: str) -> list[dict]:
        """Word 解析"""
        pass

    async def _parse_excel(self, file_path: str) -> list[dict]:
        """Excel 解析"""
        pass

    async def _parse_markdown(self, file_path: str) -> list[dict]:
        """Markdown 解析"""
        pass

    async def _parse_text(self, file_path: str) -> list[dict]:
        """纯文本解析"""
        pass

    async def _parse_html(self, file_path: str) -> list[dict]:
        """HTML 解析"""
        pass


parser = DocumentParser()
