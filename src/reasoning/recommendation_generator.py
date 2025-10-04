"""
Recommendation generator for creating user-friendly safety recommendations
"""

import json
from typing import List, Dict, Any, Optional
from openai import OpenAI
from .models import SafetyRecommendation, EquipmentItem, CostAnalysis
from ..perception.models import UserProfile, RiskProfile


class RecommendationGenerator:
    """Generate user-friendly recommendations and product suggestions"""
    
    def __init__(self, openai_api_key: str, model: str = "gpt-4-turbo-preview"):
        self.client = OpenAI(api_key=openai_api_key)
        self.model = model
    
    def generate_recommendation_summary(self, safety_recommendation: SafetyRecommendation, 
                                      user_profile: UserProfile) -> str:
        """
        Generate a user-friendly summary of safety recommendations
        
        Args:
            safety_recommendation: Detailed safety recommendation
            user_profile: User profile information
            
        Returns:
            Formatted recommendation summary
        """
        
        system_prompt = """
        You are SafePack AI, providing safety equipment recommendations for FirstAidShop.gr.
        
        Generate a clear, actionable summary of safety recommendations in formal Greek.
        Focus on:
        1. What is legally required vs. recommended
        2. Priority order for implementation
        3. Clear next steps
        4. Cost considerations
        5. Legal compliance benefits
        
        Be professional, helpful, and specific about legal requirements.
        """
        
        user_prompt = f"""
        Generate a comprehensive recommendation summary for:
        
        USER PROFILE: {user_profile.user_type.value} - {user_profile.business_sector.value if user_profile.business_sector else 'General use'}
        
        MANDATORY EQUIPMENT:
        {json.dumps([item.model_dump() for item in safety_recommendation.mandatory_equipment], indent=2)}
        
        RECOMMENDED EQUIPMENT:
        {json.dumps([item.model_dump() for item in safety_recommendation.recommended_equipment], indent=2)}
        
        TRAINING REQUIREMENTS:
        {safety_recommendation.training_requirements}
        
        APPLICABLE LAWS:
        {safety_recommendation.applicable_laws}
        
        Create a structured summary that includes:
        1. Executive summary
        2. Legal requirements (mandatory items)
        3. Best practices (recommended items)
        4. Implementation timeline
        5. Cost considerations
        6. Next steps
        
        Format as clear, actionable text in formal Greek.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating recommendation summary: {e}")
            return self._get_default_summary(safety_recommendation)
    
    def generate_product_suggestions(self, equipment_items: List[EquipmentItem], 
                                   user_profile: UserProfile) -> List[Dict[str, Any]]:
        """
        Generate specific product suggestions from FirstAidShop.gr
        
        Args:
            equipment_items: List of recommended equipment
            user_profile: User profile for context
            
        Returns:
            List of product suggestions with SKUs and links
        """
        suggestions = []
        
        for item in equipment_items:
            suggestion = {
                "equipment_name": item.name,
                "description": item.description,
                "requirement_type": item.requirement_type.value,
                "category": item.category.value,
                "quantity": item.quantity or 1,
                "legal_citations": item.legal_citations,
                "covered_risks": item.covered_risks,
                "usage_instructions": item.usage_instructions,
                "product_suggestions": self._get_product_suggestions_for_item(item, user_profile)
            }
            suggestions.append(suggestion)
        
        return suggestions
    
    def _get_product_suggestions_for_item(self, item: EquipmentItem, 
                                        user_profile: UserProfile) -> List[Dict[str, Any]]:
        """Get specific product suggestions for an equipment item"""
        
        # This would typically query the FirstAidShop.gr API or database
        # For now, we'll provide mock suggestions based on equipment category
        
        product_mapping = {
            "first_aid_basic": [
                {
                    "name": "Βασικό Κιτ Πρώτων Βοηθειών 25 αντικείμενα",
                    "sku": "BASIC-25",
                    "url": "https://firstaidshop.gr/products/basic-first-aid-kit-25",
                    "price": 45.00,
                    "description": "Πλήρες κιτ πρώτων βοηθειών για γραφεία και μικρές επιχειρήσεις"
                }
            ],
            "first_aid_advanced": [
                {
                    "name": "Επαγγελματικό Κιτ Πρώτων Βοηθειών 50 αντικείμενα",
                    "sku": "PROF-50",
                    "url": "https://firstaidshop.gr/products/professional-first-aid-kit-50",
                    "price": 89.00,
                    "description": "Επαγγελματικό κιτ για μεγάλες επιχειρήσεις και δημόσιους χώρους"
                }
            ],
            "burn_treatment": [
                {
                    "name": "Κιτ Θεραπείας Εγκαυμάτων",
                    "sku": "BURN-KIT",
                    "url": "https://firstaidshop.gr/products/burn-treatment-kit",
                    "price": 35.00,
                    "description": "Ειδικός εξοπλισμός για θεραπεία εγκαυμάτων"
                }
            ],
            "cardiac_emergency": [
                {
                    "name": "Αυτόματος Απινευστήρας AED",
                    "sku": "AED-BASIC",
                    "url": "https://firstaidshop.gr/products/defibrillator-aed",
                    "price": 1200.00,
                    "description": "Αυτόματος εξωτερικός απινευστήρας για έκτακτες περιπτώσεις"
                }
            ],
            "fire_safety": [
                {
                    "name": "Πυροσβεστήρας 6kg ABC",
                    "sku": "FIRE-6ABC",
                    "url": "https://firstaidshop.gr/products/fire-extinguisher-6kg-abc",
                    "price": 65.00,
                    "description": "Πυροσβεστήρας για όλους τους τύπους πυρκαγιών"
                }
            ]
        }
        
        # Get suggestions based on category
        suggestions = product_mapping.get(item.category.value, [])
        
        # Filter based on user profile if needed
        if user_profile.user_type.value == "individual":
            # For individuals, suggest smaller/cheaper options
            suggestions = [s for s in suggestions if s.get("price", 0) < 100]
        
        return suggestions
    
    def generate_cost_analysis(self, safety_recommendation: SafetyRecommendation, 
                             user_profile: UserProfile) -> CostAnalysis:
        """
        Generate cost analysis for the recommendations
        
        Args:
            safety_recommendation: Safety recommendation
            user_profile: User profile for context
            
        Returns:
            Cost analysis with breakdown
        """
        
        mandatory_cost = 0.0
        recommended_cost = 0.0
        optional_cost = 0.0
        cost_breakdown = {}
        
        # Calculate costs for mandatory equipment
        for item in safety_recommendation.mandatory_equipment:
            suggestions = self._get_product_suggestions_for_item(item, user_profile)
            if suggestions:
                item_cost = suggestions[0].get("price", 0) * (item.quantity or 1)
                mandatory_cost += item_cost
                cost_breakdown[item.name] = item_cost
        
        # Calculate costs for recommended equipment
        for item in safety_recommendation.recommended_equipment:
            suggestions = self._get_product_suggestions_for_item(item, user_profile)
            if suggestions:
                item_cost = suggestions[0].get("price", 0) * (item.quantity or 1)
                recommended_cost += item_cost
                cost_breakdown[item.name] = item_cost
        
        # Calculate costs for optional equipment
        for item in safety_recommendation.optional_equipment:
            suggestions = self._get_product_suggestions_for_item(item, user_profile)
            if suggestions:
                item_cost = suggestions[0].get("price", 0) * (item.quantity or 1)
                optional_cost += item_cost
                cost_breakdown[item.name] = item_cost
        
        # Estimate training costs
        training_costs = len(safety_recommendation.training_requirements) * 150.0  # €150 per training
        
        # Estimate maintenance costs (annual)
        maintenance_costs = (mandatory_cost + recommended_cost) * 0.1  # 10% of equipment cost
        
        total_cost = mandatory_cost + recommended_cost + optional_cost + training_costs + maintenance_costs
        
        return CostAnalysis(
            mandatory_equipment_cost=mandatory_cost,
            recommended_equipment_cost=recommended_cost,
            optional_equipment_cost=optional_cost,
            training_costs=training_costs,
            maintenance_costs=maintenance_costs,
            total_estimated_cost=total_cost,
            cost_breakdown=cost_breakdown,
            cost_justification=self._generate_cost_justification(safety_recommendation),
            roi_considerations=self._generate_roi_considerations(user_profile)
        )
    
    def _generate_cost_justification(self, safety_recommendation: SafetyRecommendation) -> List[str]:
        """Generate cost justification points"""
        justifications = []
        
        if safety_recommendation.mandatory_equipment:
            justifications.append("Υποχρεωτικός εξοπλισμός σύμφωνα με την ελληνική νομοθεσία")
        
        if safety_recommendation.recommended_equipment:
            justifications.append("Συνιστώμενος εξοπλισμός για καλύτερη προστασία")
        
        justifications.append("Επένδυση στην ασφάλεια και την ευημερία των εργαζομένων")
        justifications.append("Μείωση κινδύνου νομικών κυρώσεων")
        justifications.append("Βελτίωση της εικόνας της επιχείρησης")
        
        return justifications
    
    def _generate_roi_considerations(self, user_profile: UserProfile) -> List[str]:
        """Generate ROI considerations"""
        considerations = []
        
        if user_profile.user_type.value == "business":
            considerations.append("Μείωση ασφαλιστικών ασφαλίστρων")
            considerations.append("Αποφυγή προστίμων και κυρώσεων")
            considerations.append("Αύξηση παραγωγικότητας εργαζομένων")
            considerations.append("Βελτίωση φήμης επιχείρησης")
        
        considerations.append("Ειρήνη και ασφάλεια για όλους")
        considerations.append("Προστασία της περιουσίας")
        
        return considerations
    
    def _get_default_summary(self, safety_recommendation: SafetyRecommendation) -> str:
        """Get default summary in case of error"""
        return f"""
        Σύνοψη Συστάσεων Ασφαλείας
        
        Υποχρεωτικός Εξοπλισμός:
        {len(safety_recommendation.mandatory_equipment)} είδη υποχρεωτικού εξοπλισμού
        
        Συνιστώμενος Εξοπλισμός:
        {len(safety_recommendation.recommended_equipment)} είδη συνιστώμενου εξοπλισμού
        
        Εκπαίδευση:
        {', '.join(safety_recommendation.training_requirements)}
        
        Επόμενα Βήματα:
        {', '.join(safety_recommendation.next_steps)}
        """
