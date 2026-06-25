"""
Python Vulnerability Analyzer

AST-based static analysis for detecting security vulnerabilities in Python code.
Implements rule-based detection with support for custom rules.
"""

import ast
import re
from typing import List, Dict, Optional, Set, Tuple
from dataclasses import dataclass
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class SeverityLevel(Enum):
    """Severity levels for vulnerabilities"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

@dataclass
class VulnerabilityFinding:
    """Data class representing a security vulnerability finding"""
    rule_id: str
    severity: SeverityLevel
    title: str
    description: str
    file_path: str
    line_number: int
    column: int
    code_snippet: str
    vulnerable_code: str
    recommendation: str
    references: List[str] = None
    confidence: float = 1.0

class PythonAnalyzer:
    """Python AST-based vulnerability analyzer"""

    def __init__(self):
        # Initialize vulnerability rules
        self.rules = self._initialize_rules()
        self.findings = []

    def _initialize_rules(self) -> Dict[str, Dict]:
        """Initialize vulnerability detection rules"""
        return {
            # SQL Injection
            'PY001': {
                'severity': SeverityLevel.CRITICAL,
                'title': 'SQL Injection Vulnerability',
                'description': 'User input is directly concatenated into SQL queries without parameterization.',
                'patterns': [
                    'execute("SELECT.*%s.*")',
                    'execute("SELECT.*" +.*+)',
                    'execute(f"SELECT.*{.*}.*")',
                    'cursor.execute("SELECT.*%s.*")',
                    'cursor.execute("SELECT.*" +.*+)',
                    'cursor.execute(f"SELECT.*{.*}.*")'
                ],
                'recommendation': 'Use parameterized queries with placeholders instead of string concatenation.',
                'references': ['https://owasp.org/www-community/attacks/SQL_Injection']
            },

            # Command Injection
            'PY002': {
                'severity': SeverityLevel.CRITICAL,
                'title': 'Command Injection Vulnerability',
                'description': 'User input is passed directly to shell commands without proper sanitization.',
                'patterns': [
                    'os.system.*input\\(.*\\)',
                    'subprocess.call.*input\\(.*\\)',
                    'subprocess.run.*input\\(.*\\)',
                    'subprocess.Popen.*input\\(.*\\)',
                    'os.popen.*input\\(.*\\)',
                    'os.system.*request.*',
                    'subprocess.*shell=True.*input\\(.*\\)'
                ],
                'recommendation': 'Use subprocess with explicit command lists and shell=False, or use proper input validation.',
                'references': ['https://owasp.org/www-community/attacks/Command_Injection']
            },

            # Hardcoded Secrets
            'PY003': {
                'severity': SeverityLevel.HIGH,
                'title': 'Hardcoded Secret',
                'description': 'Potential hardcoded secrets found in source code.',
                'patterns': [
                    r'password\s*=\s*[\'"].*[\'"]',
                    r'secret\s*=\s*[\'"].*[\'"]',
                    r'api_key\s*=\s*[\'"].*[\'"]',
                    r'access_token\s*=\s*[\'"].*[\'"]',
                    r'private_key\s*=\s*[\'"].*[\'"]',
                    r'AWS_SECRET.*=\s*[\'"].*[\'"]',
                    r'DB_PASSWORD.*=\s*[\'"].*[\'"]'
                ],
                'recommendation': 'Store secrets in environment variables or secret management systems.',
                'references': ['https://owasp.org/www-project-top-ten/2017/A3_2017-Sensitive_Data_Exposure']
            },

            # Unsafe Deserialization
            'PY004': {
                'severity': SeverityLevel.HIGH,
                'title': 'Unsafe Deserialization',
                'description': 'Use of unsafe deserialization methods that can lead to remote code execution.',
                'patterns': [
                    'pickle.loads\\(.*\\)',
                    'pickle.load\\(.*\\)',
                    'yaml.load\\(.*\\)',
                    'yaml.unsafe_load\\(.*\\)',
                    'cPickle.loads\\(.*\\)',
                    'cPickle.load\\(.*\\)'
                ],
                'recommendation': 'Use safe alternatives like json.loads() or implement proper validation.',
                'references': ['https://owasp.org/www-community/vulnerabilities/Deserialization_of_untrusted_data']
            },

            # Weak Cryptography
            'PY005': {
                'severity': SeverityLevel.MEDIUM,
                'title': 'Weak Cryptographic Algorithm',
                'description': 'Use of weak or deprecated cryptographic algorithms.',
                'patterns': [
                    'md5\\(.*\\)',
                    'sha1\\(.*\\)',
                    'DES.*new\\(.*\\)',
                    'ARC4.*new\\(.*\\)',
                    'Crypto.Cipher.ARC2',
                    'Crypto.Cipher.Blowfish'
                ],
                'recommendation': 'Use strong algorithms like SHA-256, SHA-3, or AES with appropriate key sizes.',
                'references': ['https://owasp.org/www-community/vulnerabilities/Insufficient_Entropy']
            },

            # Dangerous eval() usage
            'PY006': {
                'severity': SeverityLevel.CRITICAL,
                'title': 'Dangerous eval() Usage',
                'description': 'Use of eval() with user-controlled input can lead to code injection.',
                'patterns': [
                    'eval\\(.*input\\(.*\\)',
                    'eval\\(.*request.*\\)',
                    'eval\\(.*get\\(.*\\)',
                    'eval\\(.*post\\(.*\\)',
                    'eval\\(.*args\\[.*\\]',
                    'eval\\(.*kwargs\\[.*\\]'
                ],
                'recommendation': 'Avoid using eval() with untrusted input. Use safer alternatives.',
                'references': ['https://owasp.org/www-community/attacks/Code_Injection']
            },

            # Dangerous exec() usage
            'PY007': {
                'severity': SeverityLevel.CRITICAL,
                'title': 'Dangerous exec() Usage',
                'description': 'Use of exec() with user-controlled input can lead to code execution.',
                'patterns': [
                    'exec\\(.*input\\(.*\\)',
                    'exec\\(.*request.*\\)',
                    'exec\\(.*get\\(.*\\)',
                    'exec\\(.*post\\(.*\\)',
                    'exec\\(.*args\\[.*\\]',
                    'exec\\(.*kwargs\\[.*\\]'
                ],
                'recommendation': 'Avoid using exec() with untrusted input. Use safer alternatives.',
                'references': ['https://owasp.org/www-community/attacks/Code_Injection']
            },

            # XSS Vulnerability
            'PY008': {
                'severity': SeverityLevel.HIGH,
                'title': 'Cross-Site Scripting (XSS) Vulnerability',
                'description': 'User input is directly included in HTML output without proper escaping.',
                'patterns': [
                    'return.*input\\(.*\\)',
                    'render_template.*input\\(.*\\)',
                    'Markup\\(.*input\\(.*\\)',
                    'format.*input\\(.*\\)',
                    'f".*{.*}.*"',
                    '".*" +.*input\\(.*\\)'
                ],
                'recommendation': 'Use proper HTML escaping or template auto-escaping features.',
                'references': ['https://owasp.org/www-community/attacks/xss/']
            },

            # Path Traversal
            'PY009': {
                'severity': SeverityLevel.HIGH,
                'title': 'Path Traversal Vulnerability',
                'description': 'User input is used in file paths without proper sanitization.',
                'patterns': [
                    'open\\(.*input\\(.*\\)',
                    'open\\(.*request.*\\)',
                    'os.path.join.*input\\(.*\\)',
                    'Path\\(.*input\\(.*\\)',
                    'file_path =.*input\\(.*\\)',
                    'read_file.*input\\(.*\\)'
                ],
                'recommendation': 'Use os.path.abspath() and validate paths against a whitelist.',
                'references': ['https://owasp.org/www-community/attacks/Path_Traversal']
            },

            # Missing Input Validation
            'PY010': {
                'severity': SeverityLevel.MEDIUM,
                'title': 'Missing Input Validation',
                'description': 'User input is used without proper validation or sanitization.',
                'patterns': [
                    'def.*\\(.*request.*\\):.*return.*input\\(.*\\)',
                    'def.*\\(.*request.*\\):.*return.*get\\(.*\\)',
                    'def.*\\(.*request.*\\):.*return.*post\\(.*\\)',
                    'def.*\\(.*request.*\\):.*return.*args\\[.*\\]'
                ],
                'recommendation': 'Implement proper input validation and sanitization.',
                'references': ['https://owasp.org/www-community/Input_Validation_Cheat_Sheet']
            }
        }

    def analyze_file(self, file_path: str, source_code: str) -> List[VulnerabilityFinding]:
        """
        Analyze Python source code for vulnerabilities

        Args:
            file_path: Path to the Python file
            source_code: Source code content

        Returns:
            List of vulnerability findings
        """
        self.findings = []
        self.file_path = file_path
        self.source_code = source_code

        try:
            # Parse AST
            tree = ast.parse(source_code)
            self._analyze_ast(tree, source_code)

            # Pattern-based analysis
            self._pattern_based_analysis(source_code)

        except SyntaxError as e:
            logger.error(f"Syntax error in {file_path}: {str(e)}")
        except Exception as e:
            logger.error(f"Error analyzing {file_path}: {str(e)}")

        return self.findings

    def _analyze_ast(self, node: ast.AST, source_code: str):
        """Recursively analyze AST nodes"""
        # Check for dangerous function calls
        self._check_dangerous_calls(node)

        # Check for imports
        self._check_unsafe_imports(node)

        # Recursively analyze child nodes
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self._analyze_ast(item, source_code)
            elif isinstance(value, ast.AST):
                self._analyze_ast(value, source_code)

    def _check_dangerous_calls(self, node: ast.AST):
        """Check for dangerous function calls"""
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                func_name = node.func.id

                # Check for eval/exec calls
                if func_name in ['eval', 'exec']:
                    self._add_finding_for_call(node, 'PY006' if func_name == 'eval' else 'PY007')

                # Check for subprocess calls
                elif func_name in ['system', 'popen'] and isinstance(node.func, ast.Attribute):
                    if hasattr(node.func, 'value') and isinstance(node.func.value, ast.Name):
                        if node.func.value.id == 'os':
                            self._add_finding_for_call(node, 'PY002')

            # Check for subprocess calls
            elif isinstance(node.func, ast.Attribute):
                if (hasattr(node.func, 'value') and
                    isinstance(node.func.value, ast.Name) and
                    node.func.value.id == 'subprocess'):
                    self._add_finding_for_call(node, 'PY002')

    def _check_unsafe_imports(self, node: ast.AST):
        """Check for unsafe imports"""
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in ['pickle', 'yaml', 'cPickle']:
                    self._add_import_finding(alias.name)

        elif isinstance(node, ast.ImportFrom):
            if node.module in ['pickle', 'yaml', 'cPickle']:
                self._add_import_finding(node.module)

    def _add_import_finding(self, module_name: str):
        """Add finding for unsafe import"""
        rule_id = 'PY004' if module_name in ['pickle', 'cPickle'] else None

        if rule_id and rule_id in self.rules:
            finding = VulnerabilityFinding(
                rule_id=rule_id,
                severity=self.rules[rule_id]['severity'],
                title=self.rules[rule_id]['title'],
                description=self.rules[rule_id]['description'],
                file_path=self.file_path,
                line_number=1,  # Import is at line 1 typically
                column=1,
                code_snippet=f"import {module_name}",
                vulnerable_code=f"import {module_name}",
                recommendation=self.rules[rule_id]['recommendation'],
                references=self.rules[rule_id]['references']
            )
            self.findings.append(finding)

    def _add_finding_for_call(self, node: ast.Call, rule_id: str):
        """Add finding for dangerous function call"""
        if rule_id not in self.rules:
            return

        rule = self.rules[rule_id]
        try:
            code_line = ast.get_source_segment(self.source_code, node) or ast.unparse(node)
        except:
            code_line = ast.unparse(node)

        finding = VulnerabilityFinding(
            rule_id=rule_id,
            severity=rule['severity'],
            title=rule['title'],
            description=rule['description'],
            file_path=self.file_path,
            line_number=node.lineno,
            column=node.col_offset,
            code_snippet=code_line,
            vulnerable_code=code_line,
            recommendation=rule['recommendation'],
            references=rule['references']
        )
        self.findings.append(finding)

    def _pattern_based_analysis(self, source_code: str):
        """Pattern-based vulnerability detection"""
        lines = source_code.split('\n')

        for line_num, line in enumerate(lines, 1):
            line_num = line_num  # 1-based line number

            for rule_id, rule in self.rules.items():
                for pattern in rule.get('patterns', []):
                    if re.search(pattern, line, re.IGNORECASE):
                        finding = VulnerabilityFinding(
                            rule_id=rule_id,
                            severity=rule['severity'],
                            title=rule['title'],
                            description=rule['description'],
                            file_path=self.file_path,
                            line_number=line_num,
                            column=line.find(re.search(pattern, line, re.IGNORECASE).group()) if re.search(pattern, line, re.IGNORECASE) else 0,
                            code_snippet=line.strip(),
                            vulnerable_code=line.strip(),
                            recommendation=rule['recommendation'],
                            references=rule['references']
                        )
                        self.findings.append(finding)
                        break  # Only add one finding per line per rule

    def get_findings_summary(self) -> Dict[str, int]:
        """Get summary of findings by severity"""
        summary = {
            'critical': 0,
            'high': 0,
            'medium': 0,
            'low': 0,
            'info': 0
        }

        for finding in self.findings:
            summary[finding.severity.value] += 1

        return summary

    def get_findings_by_rule(self) -> Dict[str, List[VulnerabilityFinding]]:
        """Get findings grouped by rule ID"""
        by_rule = {}
        for finding in self.findings:
            if finding.rule_id not in by_rule:
                by_rule[finding.rule_id] = []
            by_rule[finding.rule_id].append(finding)
        return by_rule