"""Content validator for insurance claims."""

import json
import re
from typing import Dict, List, Any, Tuple
from datetime import datetime


class ContentValidator:
    """Validates extracted claim information and model outputs."""
    
    REQUIRED_FIELDS = [
        'claimant_name',
        'policy_number',
        'incident_date',
        'claim_amount',
        'incident_description',
        'claim_type'
    ]
    
    CLAIM_TYPES = ['Motor', 'Home', 'Life', 'Health', 'Travel', 'Business']
    
    def __init__(self):
        """Initialize the validator."""
        pass
    
    def validate_claim(self, claim_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate claim data structure and content.
        
        Args:
            claim_data: Dictionary containing claim information
            
        Returns:
            Tuple of (is_valid, list_of_issues)
        """
        issues = []
        
        # Check for required fields
        missing_fields = []
        for field in self.REQUIRED_FIELDS:
            if field not in claim_data or claim_data[field] is None:
                missing_fields.append(field)
        
        if missing_fields:
            issues.append(f"Missing required fields: {', '.join(missing_fields)}")
        
        # Validate specific fields
        if 'policy_number' in claim_data and claim_data['policy_number']:
            if not self._validate_policy_number(claim_data['policy_number']):
                issues.append("Invalid policy number format")
        
        if 'incident_date' in claim_data and claim_data['incident_date']:
            if not self._validate_date(claim_data['incident_date']):
                issues.append("Invalid date format (expected YYYY-MM-DD)")
        
        if 'claim_amount' in claim_data and claim_data['claim_amount']:
            if not self._validate_amount(claim_data['claim_amount']):
                issues.append("Invalid claim amount")
        
        if 'email' in claim_data and claim_data['email']:
            if not self._validate_email(claim_data['email']):
                issues.append("Invalid email format")
        
        if 'contact_number' in claim_data and claim_data['contact_number']:
            if not self._validate_sa_phone(claim_data['contact_number']):
                issues.append("Invalid South African phone number")
        
        if 'claim_type' in claim_data and claim_data['claim_type']:
            if claim_data['claim_type'] not in self.CLAIM_TYPES:
                issues.append(f"Invalid claim type. Must be one of: {', '.join(self.CLAIM_TYPES)}")
        
        is_valid = len(issues) == 0
        return is_valid, issues
    
    def validate_json_output(self, output: str) -> Tuple[bool, Any, List[str]]:
        """
        Validate that model output is valid JSON.
        
        Args:
            output: String output from model
            
        Returns:
            Tuple of (is_valid, parsed_data, list_of_issues)
        """
        issues = []
        parsed_data = None
        
        # Try to extract JSON from output
        try:
            # First, try direct parsing
            parsed_data = json.loads(output)
        except json.JSONDecodeError:
            # Try to find JSON block in output
            json_match = re.search(r'\{.*\}', output, re.DOTALL)
            if json_match:
                try:
                    parsed_data = json.loads(json_match.group())
                except json.JSONDecodeError as e:
                    issues.append(f"Invalid JSON format: {str(e)}")
            else:
                issues.append("No JSON found in output")
        
        is_valid = parsed_data is not None and len(issues) == 0
        return is_valid, parsed_data, issues
    
    def _validate_policy_number(self, policy_number: str) -> bool:
        """Validate South African policy number format."""
        # South African policy numbers are typically alphanumeric, 8-15 characters
        pattern = r'^[A-Z0-9]{8,15}$'
        return bool(re.match(pattern, str(policy_number).upper()))
    
    def _validate_date(self, date_string: str) -> bool:
        """Validate date format (YYYY-MM-DD)."""
        try:
            datetime.strptime(str(date_string), '%Y-%m-%d')
            return True
        except ValueError:
            return False
    
    def _validate_amount(self, amount) -> bool:
        """Validate claim amount is a positive number."""
        try:
            # Handle string amounts like "R 50,000" or "50000"
            if isinstance(amount, str):
                # Remove currency symbols and spaces
                amount = re.sub(r'[R\s,]', '', amount)
            
            amount_float = float(amount)
            return amount_float > 0
        except (ValueError, TypeError):
            return False
    
    def _validate_email(self, email: str) -> bool:
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, str(email)))
    
    def _validate_sa_phone(self, phone: str) -> bool:
        """Validate South African phone number."""
        # Remove spaces, dashes, and parentheses
        phone = re.sub(r'[\s\-\(\)]', '', str(phone))
        
        # SA numbers: +27 or 0, followed by 9 digits
        patterns = [
            r'^\+27[0-9]{9}$',  # +27123456789
            r'^27[0-9]{9}$',     # 27123456789
            r'^0[0-9]{9}$',      # 0123456789
        ]
        
        return any(re.match(pattern, phone) for pattern in patterns)
    
    def generate_validation_report(
        self,
        claim_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive validation report.
        
        Args:
            claim_data: Dictionary containing claim information
            
        Returns:
            Dictionary with validation results
        """
        is_valid, issues = self.validate_claim(claim_data)
        
        report = {
            'status': 'VALID' if is_valid else 'INVALID',
            'is_valid': is_valid,
            'timestamp': datetime.now().isoformat(),
            'issues': issues,
            'fields_checked': len(claim_data),
            'required_fields_present': sum(
                1 for field in self.REQUIRED_FIELDS 
                if field in claim_data and claim_data[field] is not None
            ),
            'required_fields_total': len(self.REQUIRED_FIELDS)
        }
        
        return report
