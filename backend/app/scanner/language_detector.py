"""
Language Detection Module

Detects programming languages in source code files using multiple techniques:
- File extension analysis
- Content-based detection
- Shebang analysis
"""

import os
import re
from typing import Dict, Optional, Set
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class ProgrammingLanguage(Enum):
    """Supported programming languages"""
    PYTHON = "python"
    TYPESCRIPT = "typescript"
    JAVASCRIPT = "javascript"
    SQL = "sql"
    HTML = "html"
    CSS = "css"
    JAVA = "java"
    CSHARP = "csharp"
    GO = "go"
    RUST = "rust"
    PHP = "php"
    RUBY = "ruby"
    SWIFT = "swift"
    KOTLIN = "kotlin"
    BASH = "bash"
    SH = "sh"
    PERL = "perl"
    UNKNOWN = "unknown"

class LanguageDetector:
    """Language detection service"""

    def __init__(self):
        # File extension to language mapping
        self.extension_map = {
            '.py': ProgrammingLanguage.PYTHON,
            '.pyw': ProgrammingLanguage.PYTHON,
            '.ts': ProgrammingLanguage.TYPESCRIPT,
            '.tsx': ProgrammingLanguage.TYPESCRIPT,
            '.js': ProgrammingLanguage.JAVASCRIPT,
            '.jsx': ProgrammingLanguage.JAVASCRIPT,
            '.mjs': ProgrammingLanguage.JAVASCRIPT,
            '.cjs': ProgrammingLanguage.JAVASCRIPT,
            '.sql': ProgrammingLanguage.SQL,
            '.html': ProgrammingLanguage.HTML,
            '.htm': ProgrammingLanguage.HTML,
            '.css': ProgrammingLanguage.CSS,
            '.java': ProgrammingLanguage.JAVA,
            '.cs': ProgrammingLanguage.CSHARP,
            '.go': ProgrammingLanguage.GO,
            '.rs': ProgrammingLanguage.RUST,
            '.php': ProgrammingLanguage.PHP,
            '.rb': ProgrammingLanguage.RUBY,
            '.swift': ProgrammingLanguage.SWIFT,
            '.kt': ProgrammingLanguage.KOTLIN,
            '.kts': ProgrammingLanguage.KOTLIN
        }

        # Content-based detection patterns
        self.content_patterns = {
            ProgrammingLanguage.PYTHON: [
                r'def\s+\w+\s*\(.*\):',
                r'class\s+\w+\s*\(.*\):',
                r'import\s+\w+',
                r'from\s+\w+\s+import'
            ],
            ProgrammingLanguage.TYPESCRIPT: [
                r'type\s+\w+\s*=',
                r'interface\s+\w+\s*\{',
                r'import\s*\{.*\}\s*from\s*[\'"].*[\'"]',
                r'export\s+class\s+\w+'
            ],
            ProgrammingLanguage.JAVASCRIPT: [
                r'function\s+\w+\s*\(.*\)\s*\{',
                r'const\s+\w+\s*=\s*\(.*\)\s*=>',
                r'class\s+\w+\s*\{',
                r'import\s+.*\s+from\s+[\'"].*[\'"]'
            ],
            ProgrammingLanguage.SQL: [
                r'SELECT\s+.*\s+FROM\s+\w+',
                r'INSERT\s+INTO\s+\w+',
                r'UPDATE\s+\w+\s+SET',
                r'CREATE\s+TABLE\s+\w+'
            ]
        }

        # Shebang patterns
        self.shebang_patterns = {
            ProgrammingLanguage.PYTHON: r'#!/.*python',
            ProgrammingLanguage.BASH: r'#!/.*bash',
            ProgrammingLanguage.SH: r'#!/.*sh',
            ProgrammingLanguage.PERL: r'#!/.*perl',
            ProgrammingLanguage.RUBY: r'#!/.*ruby'
        }

    def detect_language(self, file_path: str, content: Optional[str] = None) -> ProgrammingLanguage:
        """
        Detect programming language of a file

        Args:
            file_path: Path to the file
            content: Optional file content for content-based detection

        Returns:
            Detected programming language
        """
        # First try extension-based detection
        extension_lang = self._detect_by_extension(file_path)
        if extension_lang != ProgrammingLanguage.UNKNOWN:
            return extension_lang

        # Try content-based detection if content is provided
        if content:
            content_lang = self._detect_by_content(content)
            if content_lang != ProgrammingLanguage.UNKNOWN:
                return content_lang

        # Try shebang detection if content is provided
        if content:
            shebang_lang = self._detect_by_shebang(content)
            if shebang_lang != ProgrammingLanguage.UNKNOWN:
                return shebang_lang

        return ProgrammingLanguage.UNKNOWN

    def _detect_by_extension(self, file_path: str) -> ProgrammingLanguage:
        """Detect language by file extension"""
        extension = os.path.splitext(file_path)[1].lower()
        return self.extension_map.get(extension, ProgrammingLanguage.UNKNOWN)

    def _detect_by_content(self, content: str) -> ProgrammingLanguage:
        """Detect language by file content patterns"""
        for language, patterns in self.content_patterns.items():
            for pattern in patterns:
                if re.search(pattern, content):
                    return language
        return ProgrammingLanguage.UNKNOWN

    def _detect_by_shebang(self, content: str) -> ProgrammingLanguage:
        """Detect language by shebang line"""
        first_line = content.split('\n')[0] if content else ''
        for language, pattern in self.shebang_patterns.items():
            if re.match(pattern, first_line.strip()):
                return language
        return ProgrammingLanguage.UNKNOWN

    def get_supported_languages(self) -> Set[str]:
        """Get set of supported language names"""
        return {lang.value for lang in ProgrammingLanguage}

    def is_supported_language(self, language: str) -> bool:
        """Check if language is supported"""
        try:
            ProgrammingLanguage(language)
            return True
        except ValueError:
            return False