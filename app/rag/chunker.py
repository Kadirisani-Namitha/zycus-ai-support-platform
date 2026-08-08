import re
from typing import Dict, List


class MarkdownChunker:
    """Markdown section-aware document chunker."""

    def __init__(self, max_chunk_words: int = 400, overlap_words: int = 50):
        self.max_chunk_words = max_chunk_words
        self.overlap_words = overlap_words

    def chunk_document(self, doc: Dict) -> List[Dict]:
        """
        Splits a markdown document into structured chunks based on headings.
        Returns a list of chunk dicts:
        {
          "chunk_id": "...",
          "source_file": "...",
          "document_title": "...",
          "section": "...",
          "text": "...",
          "word_count": int
        }
        """
        filename = doc["file_name"]
        doc_title = doc["title"]
        content = doc["content"]

        # Infer product tag from filename
        product_tag = filename.replace(".md", "").replace("-", " ").title()

        # Split content into heading sections
        heading_pattern = r"(^#{1,3}\s+.*$)"
        lines = content.splitlines()

        chunks = []
        current_section = "Overview"
        current_lines = []

        for line in lines:
            if re.match(heading_pattern, line, re.MULTILINE):
                # Save previous section lines if present
                if current_lines:
                    text_block = "\n".join(current_lines).strip()
                    if text_block:
                        chunks.extend(self._split_large_text(
                            text_block, filename, doc_title, current_section, product_tag
                        ))
                    current_lines = []

                # Update section header
                current_section = line.lstrip("#").strip()
                current_lines.append(line)
            else:
                current_lines.append(line)

        # Flush remaining lines
        if current_lines:
            text_block = "\n".join(current_lines).strip()
            if text_block:
                chunks.extend(self._split_large_text(
                    text_block, filename, doc_title, current_section, product_tag
                ))

        return chunks

    def _split_large_text(
        self,
        text: str,
        source_file: str,
        doc_title: str,
        section: str,
        product_tag: str
    ) -> List[Dict]:
        """Sub-chunks a text block if it exceeds max_chunk_words."""
        words = text.split()
        if len(words) <= self.max_chunk_words:
            return [{
                "chunk_id": f"{source_file}::{section}::0",
                "source_file": source_file,
                "document_title": doc_title,
                "section": section,
                "product_tag": product_tag,
                "text": text,
                "word_count": len(words)
            }]

        chunks = []
        start = 0
        sub_id = 0
        while start < len(words):
            end = min(start + self.max_chunk_words, len(words))
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)

            chunks.append({
                "chunk_id": f"{source_file}::{section}::{sub_id}",
                "source_file": source_file,
                "document_title": doc_title,
                "section": section,
                "product_tag": product_tag,
                "text": chunk_text,
                "word_count": len(chunk_words)
            })

            sub_id += 1
            if end >= len(words):
                break
            start += (self.max_chunk_words - self.overlap_words)

        return chunks
