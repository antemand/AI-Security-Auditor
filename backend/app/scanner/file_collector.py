"""
File Collector Module

Collects and filters files from repositories for security analysis.
Handles file exclusion patterns, size limits, and content filtering.
"""

import os
import fnmatch
from typing import List, Set, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class FileCollector:
    """File collection service with filtering capabilities"""

    def __init__(self):
        # Default exclusion patterns
        self.default_exclusions = {
            '*.git*',  # Git directories
            '*.svn*',  # SVN directories
            '*.hg*',   # Mercurial directories
            '*.DS_Store',  # macOS metadata
            '*.Thumbs.db',  # Windows metadata
            '*.pyc',  # Python bytecode
            '*.pyo',  # Python optimized bytecode
            '*.pyd',  # Python compiled extensions
            '*.egg-info*',  # Python egg info
            '__pycache__*',  # Python cache
            'node_modules*',  # Node.js modules
            'dist*',  # Distribution folders
            'build*',  # Build folders
            '*.log',  # Log files
            '*.tmp',  # Temporary files
            '*.bak',  # Backup files
            '*.swp',  # Vim swap files
            '*.swo',  # Vim swap files
            '*.env',  # Environment files (may contain secrets)
            '*.env.*',  # Environment files
            '*.pem',  # Private keys
            '*.key',  # Private keys
            '*.crt',  # Certificates
            '*.cer',  # Certificates
        }

        # Maximum file size (10MB default)
        self.max_file_size = 10 * 1024 * 1024  # 10MB

    def collect_files(
        self,
        base_path: str,
        exclusions: Optional[Set[str]] = None,
        max_size: Optional[int] = None
    ) -> List[str]:
        """
        Collect files from a directory with filtering

        Args:
            base_path: Base directory to scan
            exclusions: Additional exclusion patterns
            max_size: Maximum file size in bytes

        Returns:
            List of file paths
        """
        if not os.path.exists(base_path):
            raise ValueError(f"Path does not exist: {base_path}")

        if not os.path.isdir(base_path):
            raise ValueError(f"Path is not a directory: {base_path}")

        # Merge exclusions
        all_exclusions = self.default_exclusions.copy()
        if exclusions:
            all_exclusions.update(exclusions)

        # Set max size
        if max_size is not None:
            self.max_file_size = max_size

        logger.info(f"Collecting files from {base_path}")
        logger.debug(f"Exclusion patterns: {all_exclusions}")
        logger.debug(f"Max file size: {self.max_file_size} bytes")

        files = []
        for root, dirs, filenames in os.walk(base_path):
            # Filter directories
            dirs[:] = [d for d in dirs if not self._is_excluded(os.path.join(root, d), all_exclusions)]

            for filename in filenames:
                file_path = os.path.join(root, filename)

                # Check exclusions
                if self._is_excluded(file_path, all_exclusions):
                    continue

                # Check file size
                if not self._check_file_size(file_path):
                    continue

                files.append(file_path)

        logger.info(f"Collected {len(files)} files from {base_path}")
        return files

    def _is_excluded(self, path: str, exclusions: Set[str]) -> bool:
        """Check if path matches any exclusion pattern"""
        relative_path = path

        for pattern in exclusions:
            if fnmatch.fnmatch(relative_path, pattern) or fnmatch.fnmatch(os.path.basename(path), pattern):
                return True

        return False

    def _check_file_size(self, file_path: str) -> bool:
        """Check if file size is within limits"""
        try:
            size = os.path.getsize(file_path)
            if size > self.max_file_size:
                logger.warning(f"Skipping large file: {file_path} ({size} bytes)")
                return False
            return True
        except OSError as e:
            logger.warning(f"Error checking file size for {file_path}: {str(e)}")
            return False

    def filter_by_extensions(self, files: List[str], extensions: Set[str]) -> List[str]:
        """
        Filter files by extensions

        Args:
            files: List of file paths
            extensions: Set of allowed extensions (e.g., {'.py', '.js'})

        Returns:
            Filtered list of files
        """
        if not extensions:
            return files

        filtered = []
        for file_path in files:
            ext = os.path.splitext(file_path)[1].lower()
            if ext in extensions:
                filtered.append(file_path)

        return filtered

    def filter_by_content(self, files: List[str], content_patterns: List[str]) -> List[str]:
        """
        Filter files by content patterns

        Args:
            files: List of file paths
            content_patterns: List of regex patterns to search for

        Returns:
            Filtered list of files containing patterns
        """
        if not content_patterns:
            return files

        import re
        filtered = []

        for file_path in files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                    for pattern in content_patterns:
                        if re.search(pattern, content):
                            filtered.append(file_path)
                            break
            except Exception as e:
                logger.warning(f"Error reading file {file_path}: {str(e)}")
                continue

        return filtered