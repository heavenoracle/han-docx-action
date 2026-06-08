#!/usr/bin/env python3
from pathlib import Path
import zipfile


DOCUMENT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>示例标题</w:t></w:r></w:p>
    <w:p><w:r><w:t>这是一段示例正文。</w:t></w:r></w:p>
    <w:p><w:r><w:t>参考文献</w:t></w:r></w:p>
  </w:body>
</w:document>
"""


target = Path(".test-output/sample.docx")
target.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(target, "w") as package:
    package.writestr("word/document.xml", DOCUMENT)

