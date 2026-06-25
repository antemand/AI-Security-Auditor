"""
Finding Explainer Module

Uses LLM to explain security findings in natural language.
Provides detailed analysis, risk assessment, and remediation guidance.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import json
import logging
from enum import Enum

# Mock LLM interface for demonstration
class MockLLM:
    """Mock LLM interface for testing and development"""

    def __init__(self, model_name: str = "gpt-4-security"):
        self.model_name = model_name
        self.max_tokens = 4096
        self.temperature = 0.1  # Low temperature for deterministic security analysis

    def generate(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.1,
        system_message: Optional[str] = None
    ) -> str:
        """
        Generate response from LLM

        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Creativity level (0-1)
            system_message: System context message

        Returns:
            Generated response text
        """
        # In a real implementation, this would call an actual LLM API
        # For now, we'll return a mock response based on prompt content

        # Simple mock logic based on prompt type
        if "finding_explanation" in prompt.lower():
            return self._mock_finding_explanation()
        elif "fix_generation" in prompt.lower():
            return self._mock_fix_generation()
        elif "risk_assessment" in prompt.lower():
            return self._mock_risk_assessment()
        else:
            return self._mock_general_response()

    def _mock_finding_explanation(self) -> str:
        """Generate mock finding explanation response"""
        return json.dumps({
            "explanation": "This vulnerability occurs when user input is directly concatenated into SQL queries without proper parameterization. Attackers can inject malicious SQL statements that manipulate the query logic, potentially bypassing authentication, extracting sensitive data, or modifying database contents.",
            "attack_scenario": "An attacker could input ' OR '1'='1 as a username, resulting in the query SELECT * FROM users WHERE username = '' OR '1'='1', which would return all user records instead of just the intended user.",
            "impact": "Critical impact including authentication bypass, data exfiltration, data manipulation, and potential full database compromise.",
            "remediation": "Use parameterized queries with placeholders: cursor.execute('SELECT * FROM users WHERE username = %s', (username,)). This ensures user input is treated as data, not executable SQL code.",
            "references": [
                "https://owasp.org/www-community/attacks/SQL_Injection",
                "https://cwe.mitre.org/data/definitions/89.html"
            ]
        })

    def _mock_fix_generation(self) -> str:
        """Generate mock fix generation response"""
        return json.dumps({
            "secure_code": "def get_user(username):\n    query = 'SELECT * FROM users WHERE username = %s'\n    cursor.execute(query, (username,))\n    return cursor.fetchone()",
            "explanation": "The fix uses parameterized queries with %s placeholders. The database driver automatically escapes the input, preventing SQL injection attacks.",
            "best_practices": [
                "Always use parameterized queries for database access",
                "Implement input validation and sanitization",
                "Use ORM frameworks when possible",
                "Apply principle of least privilege for database users"
            ],
            "test_examples": [
                "def test_sql_injection_protection():\n    # Test that special characters don't break the query\n    result = get_user(\"' OR '1'='1\")\n    assert result is None or len(result) == 0"
            ]
        })

    def _mock_risk_assessment(self) -> str:
        """Generate mock risk assessment response"""
        return json.dumps({
            "risk_score": 8,
            "justification": "SQL injection is a critical vulnerability with high likelihood of exploitation and severe business impact. It's easily discoverable and exploitable by attackers, with potential for complete database compromise.",
            "mitigation_suggestions": [
                "Implement parameterized queries immediately",
                "Add input validation and sanitization",
                "Implement web application firewall rules",
                "Conduct regular security testing"
            ]
        })

    def _mock_general_response(self) -> str:
        """Generate general mock response"""
        return json.dumps({
            "analysis": "Security analysis completed",
            "recommendations": ["Implement secure coding practices", "Conduct regular security reviews"],
            "references": ["https://owasp.org"]
        })

class LLMProviderType(Enum):
    """Supported LLM provider types"""
    OPENAI = "openai"
    OLLAMA = "ollama"
    ANTHROPIC = "anthropic"
    MOCK = "mock"
    CUSTOM = "custom"

@dataclass
class LLMConfig:
    """Configuration for LLM provider"""
    provider: LLMProviderType
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.1
    timeout: int = 30

class FindingExplainer:
    """Explains security findings using LLM"""

    def __init__(self, config: Optional[LLMConfig] = None):
        self.config = config or LLMConfig(
            provider=LLMProviderType.MOCK,
            model_name="gpt-4-security"
        )
        self.llm = self._initialize_llm()
        self.prompt_builder = PromptBuilder()

    def _initialize_llm(self):
        """Initialize LLM based on configuration"""
        if self.config.provider == LLMProviderType.MOCK:
            return MockLLM(self.config.model_name)
        else:
            # In a real implementation, initialize actual LLM clients
            raise NotImplementedError(f"LLM provider {self.config.provider} not yet implemented")

    def explain_finding(
        self,
        repository_name: str,
        file_path: str,
        vulnerability_type: str,
        severity: str,
        code_snippet: str,
        line_number: int,
        language: str,
        framework: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Explain a security finding using LLM

        Args:
            repository_name: Name of the repository
            file_path: Path to the vulnerable file
            vulnerability_type: Type of vulnerability
            severity: Severity level
            code_snippet: Vulnerable code snippet
            line_number: Line number of vulnerability
            language: Programming language
            framework: Optional framework

        Returns:
            Dictionary containing LLM explanation
        """
        # Build context
        context = LLMContext(
            repository_name=repository_name,
            file_path=file_path,
            code_snippet=code_snippet,
            vulnerability_type=vulnerability_type,
            severity=severity,
            line_number=line_number,
            programming_language=language,
            framework=framework
        )

        # Build prompt
        prompt = self.prompt_builder.build_finding_explanation_prompt(context)

        # Get LLM response
        response = self.llm.generate(prompt)

        try:
            # Parse JSON response
            return json.loads(response)
        except json.JSONDecodeError:
            logging.error(f"Failed to parse LLM response: {response}")
            return {
                "error": "Failed to parse LLM response",
                "raw_response": response
            }

    def generate_fix(
        self,
        repository_name: str,
        file_path: str,
        vulnerability_type: str,
        severity: str,
        code_snippet: str,
        line_number: int,
        language: str,
        framework: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate secure code fix using LLM

        Args:
            repository_name: Name of the repository
            file_path: Path to the vulnerable file
            vulnerability_type: Type of vulnerability
            severity: Severity level
            code_snippet: Vulnerable code snippet
            line_number: Line number of vulnerability
            language: Programming language
            framework: Optional framework

        Returns:
            Dictionary containing secure code fix
        """
        # Build context
        context = LLMContext(
            repository_name=repository_name,
            file_path=file_path,
            code_snippet=code_snippet,
            vulnerability_type=vulnerability_type,
            severity=severity,
            line_number=line_number,
            programming_language=language,
            framework=framework
        )

        # Build prompt
        prompt = self.prompt_builder.build_fix_generation_prompt(context)

        # Get LLM response
        response = self.llm.generate(prompt)

        try:
            # Parse JSON response
            return json.loads(response)
        except json.JSONDecodeError:
            logging.error(f"Failed to parse LLM response: {response}")
            return {
                "error": "Failed to parse LLM response",
                "raw_response": response
            }

    def assess_risk(
        self,
        repository_name: str,
        file_path: str,
        vulnerability_type: str,
        severity: str,
        code_snippet: str,
        line_number: int,
        language: str
    ) -> Dict[str, Any]:
        """
        Assess risk of a security finding using LLM

        Args:
            repository_name: Name of the repository
            file_path: Path to the vulnerable file
            vulnerability_type: Type of vulnerability
            severity: Severity level
            code_snippet: Vulnerable code snippet
            line_number: Line number of vulnerability
            language: Programming language

        Returns:
            Dictionary containing risk assessment
        """
        # Build context
        context = LLMContext(
            repository_name=repository_name,
            file_path=file_path,
            code_snippet=code_snippet,
            vulnerability_type=vulnerability_type,
            severity=severity,
            line_number=line_number,
            programming_language=language
        )

        # Build prompt
        prompt = self.prompt_builder.build_risk_assessment_prompt(context)

        # Get LLM response
        response = self.llm.generate(prompt)

        try:
            # Parse JSON response
            return json.loads(response)
        except json.JSONDecodeError:
            logging.error(f"Failed to parse LLM response: {response}")
            return {
                "error": "Failed to parse LLM response",
                "raw_response": response
            }

    def get_llm_health(self) -> Dict[str, Any]:
        """Check LLM service health"""
        return {
            "status": "healthy",
            "provider": self.config.provider.value,
            "model": self.config.model_name,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature
        }

# Import the prompt builder
from app.llm.prompt_builder import PromptBuilder, LLMContext
