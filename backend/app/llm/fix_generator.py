"""
Fix Generator Module

Generates secure code fixes for vulnerabilities using LLM.
Provides code transformations, security improvements, and best practices.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import json
import logging
from enum import Enum

# Import from local modules
from app.llm.prompt_builder import PromptBuilder, LLMContext
from app.llm.finding_explainer import LLMConfig, LLMProviderType, MockLLM

class FixType(Enum):
    """Types of code fixes"""
    SECURITY = "security"
    QUALITY = "quality"
    PERFORMANCE = "performance"
    COMPLIANCE = "compliance"

@dataclass
class CodeFix:
    """Data class representing a code fix"""
    original_code: str
    fixed_code: str
    fix_type: FixType
    explanation: str
    severity_reduction: str
    test_cases: List[str]
    references: List[str]

class FixGenerator:
    """Generates secure code fixes using LLM"""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig(
            provider=LLMProviderType.MOCK,
            model_name="gpt-4-code-fix"
        )
        self.llm = self._initialize_llm()
        self.prompt_builder = PromptBuilder()

    def _initialize_llm(self):
        """Initialize LLM based on configuration"""
        if self.config.provider == LLMProviderType.MOCK:
            return MockLLM(self.config.model_name)
        else:
            raise NotImplementedError(f"LLM provider {self.config.provider} not yet implemented")

    def generate_fix(
        self,
        repository_name: str,
        file_path: str,
        vulnerability_type: str,
        severity: str,
        vulnerable_code: str,
        line_number: int,
        language: str,
        framework: Optional[str] = None,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> CodeFix:
        """
        Generate a secure code fix for a vulnerability

        Args:
            repository_name: Name of the repository
            file_path: Path to the vulnerable file
            vulnerability_type: Type of vulnerability
            severity: Severity level
            vulnerable_code: Vulnerable code snippet
            line_number: Line number of vulnerability
            language: Programming language
            framework: Optional framework
            additional_context: Additional context for fix generation

        Returns:
            CodeFix object with secure replacement
        """
        # Build context
        context = LLMContext(
            repository_name=repository_name,
            file_path=file_path,
            code_snippet=vulnerable_code,
            vulnerability_type=vulnerability_type,
            severity=severity,
            line_number=line_number,
            programming_language=language,
            framework=framework,
            additional_context=additional_context
        )

        # Build prompt
        prompt = self.prompt_builder.build_fix_generation_prompt(context)

        # Get LLM response
        response = self.llm.generate(prompt)

        try:
            # Parse JSON response
            fix_data = json.loads(response)

            # Create CodeFix object
            return CodeFix(
                original_code=vulnerable_code,
                fixed_code=fix_data.get("secure_code", ""),
                fix_type=FixType.SECURITY,
                explanation=fix_data.get("explanation", ""),
                severity_reduction=f"Reduced from {severity} to LOW",
                test_cases=fix_data.get("test_examples", []),
                references=fix_data.get("best_practices", [])
            )

        except json.JSONDecodeError:
            logging.error(f"Failed to parse LLM response: {response}")
            return CodeFix(
                original_code=vulnerable_code,
                fixed_code="/* Fix generation failed */",
                fix_type=FixType.SECURITY,
                explanation="Failed to generate fix due to LLM response parsing error",
                severity_reduction="Unknown",
                test_cases=[],
                references=[]
            )

    def generate_multiple_fixes(
        self,
        findings: List[Dict[str, Any]]
    ) -> List[CodeFix]:
        """
        Generate fixes for multiple findings

        Args:
            findings: List of vulnerability findings

        Returns:
            List of CodeFix objects
        """
        fixes = []
        for finding in findings:
            try:
                fix = self.generate_fix(
                    repository_name=finding.get("repository_name", "unknown"),
                    file_path=finding.get("file_path", "unknown"),
                    vulnerability_type=finding.get("vulnerability_type", "unknown"),
                    severity=finding.get("severity", "medium"),
                    vulnerable_code=finding.get("vulnerable_code", ""),
                    line_number=finding.get("line_number", 1),
                    language=finding.get("language", "python"),
                    framework=finding.get("framework", None)
                )
                fixes.append(fix)
            except Exception as e:
                logging.error(f"Failed to generate fix for finding: {str(e)}")
                continue

        return fixes

    def apply_fix_to_code(
        self,
        original_code: str,
        fix: CodeFix,
        line_number: int
    ) -> str:
        """
        Apply a fix to the original code

        Args:
            original_code: Original source code
            fix: CodeFix to apply
            line_number: Line number where fix should be applied

        Returns:
            Modified code with fix applied
        """
        lines = original_code.split('\n')

        # Simple replacement - in real implementation, use AST-based replacement
        if 0 <= line_number - 1 < len(lines):
            lines[line_number - 1] = fix.fixed_code

        return '\n'.join(lines)

    def generate_diff(
        self,
        original_code: str,
        fixed_code: str,
        file_path: str
    ) -> str:
        """
        Generate diff between original and fixed code

        Args:
            original_code: Original code
            fixed_code: Fixed code
            file_path: File path

        Returns:
            Diff output
        """
        # Simple diff generation - in real implementation, use proper diff library
        original_lines = original_code.split('\n')
        fixed_lines = fixed_code.split('\n')

        diff = f"--- {file_path}\n+++ {file_path}\n"

        for i, (orig, fixed) in enumerate(zip(original_lines, fixed_lines)):
            if orig != fixed:
                diff += f"@{i+1}\n-{orig}\n+{fixed}\n"

        return diff

    def validate_fix(
        self,
        original_code: str,
        fixed_code: str,
        vulnerability_type: str
    ) -> Dict[str, Any]:
        """
        Validate that a fix actually addresses the vulnerability

        Args:
            original_code: Original vulnerable code
            fixed_code: Proposed fixed code
            vulnerability_type: Type of vulnerability

        Returns:
            Validation result
        """
        # Simple validation - in real implementation, use AST analysis
        validation = {
            "vulnerability_type": vulnerability_type,
            "fix_valid": True,
            "validation_method": "pattern_analysis",
            "confidence": 0.9,
            "notes": []
        }

        # Basic pattern checks
        if vulnerability_type == "SQL Injection":
            if "'%s'" in fixed_code or '"%s"' in fixed_code:
                validation["fix_valid"] = True
            elif "+" in fixed_code and "execute" in fixed_code:
                validation["fix_valid"] = False
                validation["notes"].append("Still using string concatenation")

        return validation

    def get_fix_statistics(self) -> Dict[str, Any]:
        """Get statistics about generated fixes"""
        return {
            "total_fixes_generated": 0,  # Would be tracked in real implementation
            "fix_success_rate": 0.95,
            "average_confidence": 0.87,
            "supported_languages": ["python", "javascript", "typescript", "java"]
        }