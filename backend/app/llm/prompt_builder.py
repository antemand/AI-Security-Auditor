"""
Prompt Builder Module

Builds structured prompts for LLM-based security analysis.
Handles prompt templates, context injection, and security-specific prompting.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import json
from enum import Enum

class PromptType(Enum):
    """Types of prompts for security analysis"""
    FINDING_EXPLANATION = "finding_explanation"
    FIX_GENERATION = "fix_generation"
    RISK_ASSESSMENT = "risk_assessment"
    THREAT_MODELING = "threat_modeling"
    CODE_REVIEW = "code_review"
    SECURITY_ADVICE = "security_advice"

@dataclass
class LLMContext:
    """Context data for LLM prompts"""
    repository_name: str
    file_path: str
    code_snippet: str
    vulnerability_type: str
    severity: str
    line_number: int
    programming_language: str
    framework: Optional[str] = None
    additional_context: Optional[Dict[str, Any]] = None

class PromptBuilder:
    """Builds structured prompts for security analysis"""

    def __init__(self):
        self.prompt_templates = self._initialize_prompt_templates()

    def _initialize_prompt_templates(self) -> Dict[PromptType, str]:
        """Initialize prompt templates for different analysis types"""
        return {
            PromptType.FINDING_EXPLANATION: """
You are an expert cybersecurity analyst. Explain the following security vulnerability in detail:

Repository: {repository_name}
File: {file_path}
Line: {line_number}
Vulnerability Type: {vulnerability_type}
Severity: {severity}
Language: {programming_language}

Vulnerable Code:
```{programming_language}
{code_snippet}
```

Provide a comprehensive analysis including:
1. Technical explanation of the vulnerability
2. Attack scenario and potential impact
3. Code examples of vulnerable vs secure patterns
4. Specific remediation steps
5. References to OWASP or CWE standards

Format your response as JSON with fields: explanation, attack_scenario, impact, remediation, references.
""",

            PromptType.FIX_GENERATION: """
You are an expert secure coding assistant. Generate a secure fix for the following vulnerability:

Repository: {repository_name}
File: {file_path}
Line: {line_number}
Vulnerability Type: {vulnerability_type}
Severity: {severity}
Language: {programming_language}
Framework: {framework}

Vulnerable Code:
```{programming_language}
{code_snippet}
```

Provide:
1. Secure replacement code
2. Explanation of security improvements
3. Additional security best practices
4. Unit test examples for the fix

Format your response as JSON with fields: secure_code, explanation, best_practices, test_examples.
""",

            PromptType.RISK_ASSESSMENT: """
You are a risk assessment expert. Analyze the following security finding:

Repository: {repository_name}
File: {file_path}
Vulnerability: {vulnerability_type}
Severity: {severity}
Code Context: {code_snippet}

Assess the risk considering:
- Likelihood of exploitation
- Potential business impact
- Ease of exploitation
- Prevalence in similar applications
- Mitigating factors

Provide a risk score (1-10) and detailed justification.
Format as JSON: risk_score, justification, mitigation_suggestions.
""",

            PromptType.THREAT_MODELING: """
You are a threat modeling expert. Analyze the following code for potential threats:

Repository: {repository_name}
File: {file_path}
Code:
```{programming_language}
{code_snippet}
```

Identify:
1. Assets involved
2. Potential threats (STRIDE methodology)
3. Attack surfaces
4. Security controls
5. Recommendations

Format as JSON: assets, threats, attack_surfaces, controls, recommendations.
""",

            PromptType.CODE_REVIEW: """
You are a senior security engineer. Perform a security code review:

Repository: {repository_name}
File: {file_path}
Language: {programming_language}
Framework: {framework}

Code:
```{programming_language}
{code_snippet}
```

Identify:
1. Security issues
2. Code quality issues
3. Compliance concerns
4. Best practice violations
5. Recommendations for improvement

Format as JSON: security_issues, quality_issues, compliance_issues, recommendations.
""",

            PromptType.SECURITY_ADVICE: """
You are a security advisor. Provide guidance on secure coding practices for:

Language: {programming_language}
Framework: {framework}
Context: {vulnerability_type}

Provide:
1. Top 5 security best practices
2. Common pitfalls to avoid
3. Secure coding examples
4. Tooling recommendations
5. Learning resources

Format as JSON: best_practices, pitfalls, examples, tools, resources.
"""
        }

    def build_prompt(
        self,
        prompt_type: PromptType,
        context: LLMContext,
        additional_instructions: Optional[str] = None
    ) -> str:
        """
        Build a structured prompt for LLM analysis

        Args:
            prompt_type: Type of prompt to build
            context: Context data for the prompt
            additional_instructions: Optional additional instructions

        Returns:
            Formatted prompt string
        """
        if prompt_type not in self.prompt_templates:
            raise ValueError(f"Unknown prompt type: {prompt_type}")

        template = self.prompt_templates[prompt_type]

        # Prepare context data
        prompt_data = {
            'repository_name': context.repository_name,
            'file_path': context.file_path,
            'code_snippet': context.code_snippet,
            'vulnerability_type': context.vulnerability_type,
            'severity': context.severity,
            'line_number': context.line_number,
            'programming_language': context.programming_language,
            'framework': context.framework or 'Unknown',
            'additional_context': json.dumps(context.additional_context or {})
        }

        # Format the prompt
        formatted_prompt = template.format(**prompt_data)

        # Add additional instructions if provided
        if additional_instructions:
            formatted_prompt += f"\n\nAdditional Instructions: {additional_instructions}"

        return formatted_prompt.strip()

    def build_finding_explanation_prompt(self, context: LLMContext) -> str:
        """Build prompt for vulnerability explanation"""
        return self.build_prompt(PromptType.FINDING_EXPLANATION, context)

    def build_fix_generation_prompt(self, context: LLMContext) -> str:
        """Build prompt for secure code fix generation"""
        return self.build_prompt(PromptType.FIX_GENERATION, context)

    def build_risk_assessment_prompt(self, context: LLMContext) -> str:
        """Build prompt for risk assessment"""
        return self.build_prompt(PromptType.RISK_ASSESSMENT, context)

    def build_threat_modeling_prompt(self, context: LLMContext) -> str:
        """Build prompt for threat modeling"""
        return self.build_prompt(PromptType.THREAT_MODELING, context)

    def build_code_review_prompt(self, context: LLMContext) -> str:
        """Build prompt for code review"""
        return self.build_prompt(PromptType.CODE_REVIEW, context)

    def build_security_advice_prompt(self, context: LLMContext) -> str:
        """Build prompt for security advice"""
        return self.build_prompt(PromptType.SECURITY_ADVICE, context)

    def get_available_prompt_types(self) -> List[str]:
        """Get list of available prompt types"""
        return [pt.value for pt in PromptType]

    def validate_prompt(self, prompt: str) -> bool:
        """Validate prompt structure and content"""
        if not prompt or len(prompt.strip()) == 0:
            return False

        # Check for minimum length
        if len(prompt) < 50:
            return False

        # Check for required sections (basic validation)
        required_sections = ['Repository:', 'File:', 'Vulnerability:']
        for section in required_sections:
            if section not in prompt:
                return False

        return True