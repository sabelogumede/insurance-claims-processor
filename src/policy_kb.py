"""Simple knowledge base for insurance policies (RAG component)."""

from typing import Dict, List


class PolicyKnowledgeBase:
    """Simple knowledge base containing policy information."""
    
    def __init__(self):
        """Initialize the knowledge base with sample policies."""
        self.policies = {
            'motor': {
                'coverage_types': [
                    'Comprehensive cover',
                    'Third-party, fire and theft',
                    'Third-party only'
                ],
                'standard_coverage': {
                    'accident_damage': 'Covered up to vehicle value',
                    'theft': 'Covered up to vehicle value',
                    'fire_damage': 'Covered up to vehicle value',
                    'third_party_liability': 'Up to R5 million',
                    'windscreen': 'Covered (may have excess)',
                    'hail_damage': 'Covered under comprehensive'
                },
                'exclusions': [
                    'Wear and tear',
                    'Mechanical or electrical breakdown',
                    'Damage while driving under influence',
                    'Using vehicle for illegal purposes',
                    'Damage to tyres (unless from insured incident)'
                ],
                'excess': 'Standard excess: R3,000 - R5,000 depending on driver age',
                'claim_limits': {
                    'max_claim': 'Vehicle retail value',
                    'windscreen': 'R5,000 per claim'
                }
            },
            'home': {
                'coverage_types': [
                    'Building insurance',
                    'Contents insurance',
                    'Combined building and contents'
                ],
                'standard_coverage': {
                    'fire': 'Full replacement value',
                    'storm_damage': 'Covered including water damage',
                    'theft': 'Covered for contents',
                    'burst_geysers': 'Covered including water damage',
                    'malicious_damage': 'Covered',
                    'lightning': 'Covered',
                    'falling_trees': 'Covered for storm-related damage'
                },
                'exclusions': [
                    'Wear and tear',
                    'Poor maintenance',
                    'Gradual deterioration',
                    'Damage by domestic pets',
                    'Damage during renovations (unless disclosed)'
                ],
                'excess': 'Standard excess: R1,000 - R2,500',
                'claim_limits': {
                    'building': 'Sum insured amount',
                    'contents': 'Sum insured amount',
                    'all_risks_items': 'Specified per item'
                },
                'additional_benefits': [
                    'Emergency accommodation (up to R10,000)',
                    'Emergency repairs (up to R10,000)',
                    'Debris removal'
                ]
            },
            'health': {
                'coverage_types': [
                    'Hospital plan',
                    'Comprehensive medical aid',
                    'Savings plan'
                ],
                'standard_coverage': {
                    'hospitalization': 'Private or semi-private ward',
                    'surgery': 'Covered at 100% of scheme rate',
                    'specialists': 'Covered (may require referral)',
                    'emergency_care': 'Covered',
                    'chronic_medication': 'Covered (registered conditions)',
                    'day_procedures': 'Covered'
                },
                'exclusions': [
                    'Pre-existing conditions (first 12 months)',
                    'Cosmetic procedures (non-medical)',
                    'Experimental treatments',
                    'Over-the-counter medications',
                    'Non-emergency overseas treatment'
                ],
                'copayments': {
                    'emergency_room': 'R500 if not admitted',
                    'specialists': '20% co-payment on certain plans'
                },
                'claim_limits': {
                    'annual_limit': 'Unlimited (comprehensive)',
                    'day_to_day': 'R25,000 per year',
                    'chronic_conditions': 'As per PMB list'
                },
                'preauthorization_required': [
                    'Elective surgery',
                    'Hospitalization (non-emergency)',
                    'Specialist procedures',
                    'MRI and CT scans'
                ]
            },
            'life': {
                'coverage_types': [
                    'Term life insurance',
                    'Whole life insurance',
                    'Funeral cover'
                ],
                'standard_coverage': {
                    'death': 'Sum assured',
                    'permanent_disability': 'Percentage of sum assured',
                    'critical_illness': 'Lump sum on diagnosis',
                    'terminal_illness': 'Accelerated benefit'
                },
                'exclusions': [
                    'Suicide (first 24 months)',
                    'Death during criminal activity',
                    'Pre-existing undisclosed conditions',
                    'War and terrorism (some policies)'
                ],
                'waiting_periods': {
                    'natural_death': '6 months',
                    'accidental_death': 'None',
                    'suicide': '24 months'
                }
            }
        }
    
    def get_policy_info(self, claim_type: str) -> Dict:
        """
        Get policy information for a specific claim type.
        
        Args:
            claim_type: Type of claim (Motor, Home, Health, Life)
            
        Returns:
            Dictionary with policy information
        """
        claim_type_lower = claim_type.lower()
        return self.policies.get(claim_type_lower, {})
    
    def get_relevant_context(self, claim_data: Dict) -> str:
        """
        Get relevant policy context for a claim.
        
        Args:
            claim_data: Extracted claim information
            
        Returns:
            Formatted string with relevant policy information
        """
        claim_type = claim_data.get('claim_type', '').lower()
        policy_info = self.get_policy_info(claim_type)
        
        if not policy_info:
            return "No specific policy information available."
        
        # Format policy information as text
        context_parts = [
            f"Policy Type: {claim_type.upper()}",
            "",
            "Coverage Information:"
        ]
        
        if 'standard_coverage' in policy_info:
            context_parts.append("Standard Coverage:")
            for key, value in policy_info['standard_coverage'].items():
                context_parts.append(f"  - {key.replace('_', ' ').title()}: {value}")
        
        if 'exclusions' in policy_info:
            context_parts.append("\nExclusions:")
            for exclusion in policy_info['exclusions']:
                context_parts.append(f"  - {exclusion}")
        
        if 'excess' in policy_info:
            context_parts.append(f"\nExcess: {policy_info['excess']}")
        
        if 'claim_limits' in policy_info:
            context_parts.append("\nClaim Limits:")
            for key, value in policy_info['claim_limits'].items():
                context_parts.append(f"  - {key.replace('_', ' ').title()}: {value}")
        
        if 'additional_benefits' in policy_info:
            context_parts.append("\nAdditional Benefits:")
            for benefit in policy_info['additional_benefits']:
                context_parts.append(f"  - {benefit}")
        
        return "\n".join(context_parts)
    
    def check_coverage(self, claim_data: Dict) -> Dict:
        """
        Check if a claim is likely covered based on policy rules.
        
        Args:
            claim_data: Extracted claim information
            
        Returns:
            Dictionary with coverage assessment
        """
        claim_type = claim_data.get('claim_type', '').lower()
        policy_info = self.get_policy_info(claim_type)
        
        if not policy_info:
            return {
                'status': 'UNKNOWN',
                'message': 'Policy type not recognized'
            }
        
        # Simple coverage check based on exclusions
        incident_desc = claim_data.get('incident_description', '').lower()
        
        # Check for common exclusion keywords
        exclusions = policy_info.get('exclusions', [])
        potential_issues = []
        
        exclusion_keywords = {
            'wear and tear': ['wear', 'tear', 'old', 'deteriorat'],
            'maintenance': ['maintenance', 'neglect'],
            'illegal': ['illegal', 'drunk', 'influence'],
        }
        
        for exclusion in exclusions:
            exclusion_lower = exclusion.lower()
            for keyword_set in exclusion_keywords.values():
                if any(keyword in incident_desc for keyword in keyword_set):
                    if any(key_term in exclusion_lower for key_term in keyword_set):
                        potential_issues.append(exclusion)
        
        if potential_issues:
            return {
                'status': 'REVIEW_REQUIRED',
                'message': 'Potential exclusions detected',
                'potential_exclusions': potential_issues
            }
        
        return {
            'status': 'LIKELY_COVERED',
            'message': 'No obvious exclusions detected'
        }
