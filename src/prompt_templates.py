"""Prompt template manager for standardized prompts."""


class PromptTemplateManager:
    """Manages prompt templates for different tasks."""
    
    def __init__(self):
        self.templates = {
            "extract_info": """You are an expert insurance claims processor. Extract the following information from this insurance claim document and return it in valid JSON format.

Required fields:
- claimant_name: Full name of the person making the claim
- policy_number: The insurance policy number
- incident_date: Date of the incident (format: YYYY-MM-DD)
- claim_amount: Total amount claimed (in ZAR)
- incident_description: Brief description of what happened
- incident_location: Where the incident occurred
- contact_number: Phone number of claimant
- email: Email address of claimant
- claim_type: Type of claim (e.g., Motor, Home, Life, Health)

Document:
{document_text}

Return ONLY valid JSON with the extracted information. If a field is not found, use null.""",
            
            "generate_summary": """Based on the following extracted information from an insurance claim, generate a concise professional summary suitable for an insurance assessor.

Extracted Information:
{extracted_info}

Generate a 2-3 paragraph summary that includes:
1. Key details about the claimant and policy
2. Overview of the incident
3. Claim amount and next steps recommendation

Be professional and factual.""",
            
            "generate_summary_with_policy": """Based on the following extracted information from an insurance claim and relevant policy information, generate a concise professional summary suitable for an insurance assessor.

Extracted Information:
{extracted_info}

Relevant Policy Information:
{policy_context}

Generate a 2-3 paragraph summary that includes:
1. Key details about the claimant and policy
2. Overview of the incident
3. Policy coverage analysis
4. Claim amount and recommendation (approve, investigate further, or reject with reasoning)

Be professional and factual.""",
            
            "validate_claim": """Review this insurance claim information and identify any potential issues, missing information, or red flags.

Claim Information:
{claim_info}

Provide:
1. Validation status (VALID, INCOMPLETE, or SUSPICIOUS)
2. List of any missing required fields
3. Any inconsistencies or concerns
4. Recommendations for next steps

Return response in JSON format.""",
        }
    
    def get_prompt(self, template_name: str, **kwargs) -> str:
        """
        Get a prompt template and fill in the variables.
        
        Args:
            template_name: Name of the template to retrieve
            **kwargs: Variables to insert into the template
            
        Returns:
            Formatted prompt string
            
        Raises:
            ValueError: If template not found
        """
        template = self.templates.get(template_name)
        if not template:
            raise ValueError(f"Template '{template_name}' not found")
        
        try:
            return template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing required variable for template: {e}")
    
    def add_template(self, name: str, template: str):
        """Add a new template or update existing one."""
        self.templates[name] = template
    
    def list_templates(self) -> list:
        """List all available template names."""
        return list(self.templates.keys())
