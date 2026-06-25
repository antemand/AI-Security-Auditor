"""
Repository Scanner Module

Scans source code repositories to collect file inventory, language detection,
and structural information for security analysis.
"""

import os
import ast
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import logging
from enum import Enum

# Configure logging
logger = logging.getLogger(__name__)

class FileType(Enum):
    """Supported file types for security analysis"""
    PYTHON = "py"
    TYPESCRIPT = "ts"
    JAVASCRIPT = "js"
    SQL = "sql"
    CONFIG = "config"
    OTHER = "other"

@dataclass
class FileInfo:
    """Data class representing file information"""
    path: str
    relative_path: str
    file_type: FileType
    size: int
    line_count: int
    extension: str

@dataclass
class RepositoryScanResult:
    """Data class representing repository scan results"""
    base_path: str
    files: List[FileInfo]
    python_files: List[FileInfo]
    total_files: int
    total_lines: int
    languages: Dict[str, int]

class RepositoryScanner:
    """Main repository scanner class"""

    def __init__(self):
        self.supported_extensions = {
            '.py': FileType.PYTHON,
            '.ts': FileType.TYPESCRIPT,
            '.js': FileType.JAVASCRIPT,
            '.sql': FileType.SQL,
            '.json': FileType.CONFIG,
            '.yaml': FileType.CONFIG,
            '.yml': FileType.CONFIG,
            '.xml': FileType.CONFIG,
            '.toml': FileType.CONFIG,
            '.ini': FileType.CONFIG
        }

    def scan_repository(self, repository_path: str) -> RepositoryScanResult:
        """
        Scan a repository and return structured information

        Args:
            repository_path: Path to the repository

        Returns:
            RepositoryScanResult containing scan information

        Raises:
            ValueError: If repository path is invalid
            Exception: For other scan errors
        """
        if not os.path.exists(repository_path):
            raise ValueError(f"Repository path does not exist: {repository_path}")

        if not os.path.isdir(repository_path):
            raise ValueError(f"Repository path is not a directory: {repository_path}")

        logger.info(f"Starting scan of repository: {repository_path}")

        try:
            files = self._collect_files(repository_path)
            scan_result = self._create_scan_result(repository_path, files)

            logger.info(f"Scan completed: {len(files)} files, {scan_result.total_lines} lines")
            return scan_result

        except Exception as e:
            logger.error(f"Error scanning repository: {str(e)}")
            raise

    def _collect_files(self, base_path: str) -> List[FileInfo]:
        """Recursively collect files from repository"""
        files = []

        for root, _, filenames in os.walk(base_path):
            for filename in filenames:
                file_path = os.path.join(root, filename)
                relative_path = os.path.relpath(file_path, base_path)

                try:
                    file_info = self._create_file_info(file_path, relative_path, base_path)
                    if file_info:
                        files.append(file_info)
                except Exception as e:
                    logger.warning(f"Error processing file {file_path}: {str(e)}")
                    continue

        return files

    def _create_file_info(self, file_path: str, relative_path: str, base_path: str) -> Optional[FileInfo]:
        """Create FileInfo object for a single file"""
        try:
            # Get file stats
            stat = os.stat(file_path)
            size = stat.st_size

            # Count lines
            line_count = self._count_file_lines(file_path)

            # Determine file type
            extension = os.path.splitext(file_path)[1].lower()
            file_type = self.supported_extensions.get(extension, FileType.OTHER)

            return FileInfo(
                path=file_path,
                relative_path=relative_path,
                file_type=file_type,
                size=size,
                line_count=line_count,
                extension=extension
            )

        except Exception as e:
            logger.error(f"Error creating file info for {file_path}: {str(e)}")
            return None

    def _count_file_lines(self, file_path: str) -> int:
        """Count lines in a file efficiently"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return sum(1 for _ in f)
        except Exception as e:
            logger.warning(f"Error counting lines in {file_path}: {str(e)}")
            return 0

    def _create_scan_result(self, base_path: str, files: List[FileInfo]) -> RepositoryScanResult:
        """Create scan result from collected files"""
        python_files = [f for f in files if f.file_type == FileType.PYTHON]
        total_lines = sum(f.line_count for f in files)

        # Count languages
        languages = {}
        for file_info in files:
            lang = file_info.file_type.value
            languages[lang] = languages.get(lang, 0) + 1

        return RepositoryScanResult(
            base_path=base_path,
            files=files,
            python_files=python_files,
            total_files=len(files),
            total_lines=total_lines,
            languages=languages
        )

    def get_python_file_content(self, file_info: FileInfo) -> Optional[str]:
        """Get content of a Python file"""
        if file_info.file_type != FileType.PYTHON:
            return None

        try:
            with open(file_info.path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading Python file {file_info.path}: {str(e)}")
            return None

    def parse_python_ast(self, file_info: FileInfo) -> Optional[ast.AST]:
        """Parse Python file into AST"""
        content = self.get_python_file_content(file_info)
        if not content:
            return None

        try:
            return ast.parse(content)
        except SyntaxError as e:
            logger.error(f"Syntax error in {file_info.path}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error parsing AST for {file_info.path}: {str(e)}")
            return None