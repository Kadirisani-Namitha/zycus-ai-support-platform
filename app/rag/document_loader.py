import os
from typing import Dict, List, Optional
from app.core.config import settings
from app.core.logging import logger


class KBDocumentLoader:
    """Loads markdown documents from the knowledge-base directory."""

    def __init__(self, kb_dir: Optional[str] = None):
        if kb_dir is None:
            kb_dir = os.path.join(settings.DATA_DIR, settings.KB_DIR)
        self.kb_dir = kb_dir

    def load_documents(self) -> List[Dict]:
        """
        Load all .md files in the KB directory.
        Returns a list of dicts containing file_name, file_path, title, content.
        """
        if not os.path.exists(self.kb_dir):
            logger.error(f"KB directory not found: {self.kb_dir}")
            raise FileNotFoundError(f"KB directory missing: {self.kb_dir}")

        documents = []
        for filename in sorted(os.listdir(self.kb_dir)):
            if not filename.endswith(".md"):
                continue

            file_path = os.path.join(self.kb_dir, filename)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                lines = content.splitlines()
                title = filename
                for line in lines:
                    if line.startswith("# "):
                        title = line.replace("# ", "").strip()
                        break

                documents.append({
                    "file_name": filename,
                    "file_path": file_path,
                    "title": title,
                    "content": content
                })
            except Exception as e:
                logger.error(f"Error reading KB document {filename}: {e}")

        logger.info(f"Loaded {len(documents)} KB markdown documents from {self.kb_dir}")
        return documents
