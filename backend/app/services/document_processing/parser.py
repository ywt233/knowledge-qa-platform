"""多格式文档解析器"""
from loguru import logger


class DocumentParser:

    async def parse(self, file_path: str, file_type: str) -> list[dict]:
        parser_map = {
            ".pdf": self._parse_pdf, ".docx": self._parse_docx, ".doc": self._parse_docx,
            ".xlsx": self._parse_excel, ".xls": self._parse_excel, ".csv": self._parse_csv,
            ".md": self._parse_markdown, ".txt": self._parse_text, ".html": self._parse_html,
        }
        parser = parser_map.get(file_type.lower(), self._parse_text)
        result = await parser(file_path)
        logger.info(f"Parsed {file_type}: {len(result)} paragraphs")
        return result

    async def _parse_pdf(self, path: str) -> list[dict]:
        import fitz
        paragraphs = []
        doc = fitz.open(path)
        for i in range(len(doc)):
            text = doc[i].get_text("text").strip()
            if text:
                paragraphs.append({"content": text, "metadata": {"page": i + 1, "total_pages": len(doc), "content_type": "text"}})
        doc.close()
        return paragraphs

    async def _parse_docx(self, path: str) -> list[dict]:
        from docx import Document as DocxDocument
        doc = DocxDocument(path)
        paragraphs = []
        section = ""
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text: continue
            if p.style.name.startswith("Heading"): section = text
            paragraphs.append({"content": text, "metadata": {"section": section, "content_type": "text"}})
        for ti, t in enumerate(doc.tables):
            rows = [" | ".join(c.text.strip() for c in r.cells) for r in t.rows]
            if rows: paragraphs.append({"content": "\n".join(rows), "metadata": {"content_type": "table", "table_index": ti + 1}})
        return paragraphs

    async def _parse_excel(self, path: str) -> list[dict]:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        paragraphs = []
        for sn in wb.sheetnames:
            ws = wb[sn]; headers = []
            for ri, row in enumerate(ws.iter_rows(values_only=True)):
                if all(c is None for c in row): continue
                row_data = [str(c) if c is not None else "" for c in row]
                if ri == 0: headers = row_data; continue
                if headers:
                    parts = [f"{h}: {v}" for h, v in zip(headers, row_data) if v.strip()]
                    content = "；".join(parts)
                else:
                    content = " | ".join(row_data)
                if content.strip():
                    paragraphs.append({"content": content, "metadata": {"sheet": sn, "row": ri + 1, "content_type": "table"}})
        wb.close()
        return paragraphs

    async def _parse_csv(self, path: str) -> list[dict]:
        return await self._parse_excel(path)

    async def _parse_markdown(self, path: str) -> list[dict]:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        paragraphs = []; current_section = ""; buf = []
        for line in content.split("\n"):
            if line.startswith("#"):
                if buf: paragraphs.append({"content": "\n".join(buf), "metadata": {"section": current_section or "正文", "content_type": "text"}})
                buf = []; current_section = line.lstrip("# ").strip()
            else: buf.append(line)
        if buf: paragraphs.append({"content": "\n".join(buf), "metadata": {"section": current_section or "正文", "content_type": "text"}})
        return [p for p in paragraphs if p["content"].strip()]

    async def _parse_text(self, path: str) -> list[dict]:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        return [{"content": b.strip(), "metadata": {"content_type": "text"}} for b in content.split("\n\n") if b.strip()]

    async def _parse_html(self, path: str) -> list[dict]:
        from bs4 import BeautifulSoup
        with open(path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
        for t in soup(["script", "style", "nav", "footer"]): t.decompose()
        paragraphs = []
        for tag in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "li"]):
            text = tag.get_text(strip=True)
            if text: paragraphs.append({"content": text, "metadata": {"tag": tag.name, "content_type": "heading" if tag.name.startswith("h") else "text"}})
        return paragraphs


parser = DocumentParser()
