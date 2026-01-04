class TaxEngine:
    @staticmethod
    def calculate_tax(income: float, regime: str = 'new', age: int = 30, deductions: dict = None) -> dict:
        """
        Calculate tax based on regime and age.
        deductions: dict with keys '80C', '80D', '80TTA', 'professional_tax'
        """
        if deductions is None:
            deductions = {}
            
        if regime == 'new':
            return TaxEngine._calculate_new_regime_2025(income, deductions)
        else:
            return TaxEngine._calculate_old_regime(income, age, deductions)

    @staticmethod
    def get_suggestions(income: float, deductions: dict, regime_comparison: dict) -> list:
        """
        Generate tax saving suggestions based on unused limits (Old Regime context mostly).
        """
        suggestions = []
        
        # 1. 80C Limit (1.5L)
        d_80c = deductions.get('80C', 0)
        if d_80c < 150000:
            gap = 150000 - d_80c
            suggestions.append({
                "category": "80C",
                "title": "Maximize 80C Investments",
                "text": f"You have invested ₹{d_80c:,} out of ₹1,50,000. Invest ₹{gap:,} more in ELSS, PPF, or LIC to reduce taxable income (Old Regime).",
                "potential_save": gap * 0.312 # Approx max slab savings
            })
            
        # 2. 80D Health Insurance (25k Self + 50k Parents)
        d_80d = deductions.get('80D', 0)
        # Simplified check against 25k base
        if d_80d < 25000:
             gap = 25000 - d_80d
             suggestions.append({
                "category": "80D",
                "title": "Health Insurance (Self)",
                "text": f"You can claim up to ₹25,000 for health insurance. Shortfall: ₹{gap:,}.",
                "potential_save": gap * 0.312
            })
            
        # 3. NPD 80CCD(1B) - Extra 50k
        # This is rarely extracted from Form-16 automatically unless specified, but good to suggest.
        suggestions.append({
            "category": "NPS",
            "title": "National Pension System (NPS)",
            "text": "Invest ₹50,000 in NPS Tier 1 under section 80CCD(1B) for an additional deduction over 80C.",
            "potential_save": 50000 * 0.312
        })

        # 4. Regime specific
        if regime_comparison['recommendation'] == 'New Regime':
             suggestions.append({
                "category": "Regime",
                "title": "Stick to New Regime",
                "text": "The New Regime is beneficial for you even without making more investments. Just file it!",
                "potential_save": 0
            })
        
        return suggestions

    @staticmethod
    def _calculate_new_regime_2025(income: float, deductions: dict) -> dict:
        """
        New Tax Regime Slabs (FY 2025-26 / AY 2026-27)
        ALLOWED: Standard Deduction (75k), Family Pension deduction.
        DISALLOWED: 80C, 80D, HRA, LTA, Professional Tax etc.
        """
        # Standard Deduction increased to 75,000 in Budget 2025
        standard_deduction = 75000 
        
        # New Regime usually disallows Pro Tax, but allows Employer NPS (80CCD(2)). 
        # For simplicity based on user request, assume only Std Ded is major factor for now.
        
        taxable_income = max(0, income - standard_deduction)
        
        tax = 0
        breakdown = []
        calculated_tax = 0
        
        # Slab Logic
        if taxable_income > 400000:
            amount_in_slab = min(taxable_income, 800000) - 400000
            slab_tax = amount_in_slab * 0.05
            calculated_tax += slab_tax
            breakdown.append({"slab": "₹4L - ₹8L", "rate": "5%", "tax": slab_tax})
            
        if taxable_income > 800000:
            amount_in_slab = min(taxable_income, 1200000) - 800000
            slab_tax = amount_in_slab * 0.10
            calculated_tax += slab_tax
            breakdown.append({"slab": "₹8L - ₹12L", "rate": "10%", "tax": slab_tax})
            
        if taxable_income > 1200000:
            amount_in_slab = min(taxable_income, 1600000) - 1200000
            slab_tax = amount_in_slab * 0.15
            calculated_tax += slab_tax
            breakdown.append({"slab": "₹12L - ₹16L", "rate": "15%", "tax": slab_tax})

        if taxable_income > 1600000:
            amount_in_slab = min(taxable_income, 2000000) - 1600000
            slab_tax = amount_in_slab * 0.20
            calculated_tax += slab_tax
            breakdown.append({"slab": "₹16L - ₹20L", "rate": "20%", "tax": slab_tax})
            
        if taxable_income > 2000000:
            amount_in_slab = min(taxable_income, 2400000) - 2000000
            slab_tax = amount_in_slab * 0.25
            calculated_tax += slab_tax
            breakdown.append({"slab": "₹20L - ₹24L", "rate": "25%", "tax": slab_tax})

        if taxable_income > 2400000:
            amount_in_slab = taxable_income - 2400000
            slab_tax = amount_in_slab * 0.30
            calculated_tax += slab_tax
            breakdown.append({"slab": "> ₹24L", "rate": "30%", "tax": slab_tax})

        # Rebate 87A: Tax free up to 12L
        if taxable_income <= 1200000:
            if calculated_tax > 0:
                breakdown.append({"slab": "Rebate 87A", "rate": "100%", "tax": -calculated_tax})
                calculated_tax = 0

        cess = calculated_tax * 0.04
        total_tax = calculated_tax + cess
        
        return {
            "regime": "New Regime (FY25-26)",
            "gross_income": income,
            "deductions_breakdown": {"Standard Deduction": standard_deduction},
            "total_deductions": standard_deduction,
            "taxable_income": taxable_income,
            "tax_breakdown": breakdown,
            "cess": cess,
            "total_tax": total_tax
        }

    @staticmethod
    def _calculate_old_regime(income: float, age: int, deductions: dict) -> dict:
        # Standard Deduction
        standard_deduction = 50000
        professional_tax = deductions.get('professional_tax', 0)
        
        # Chapter VI-A Deductions
        dec_80c = min(deductions.get('80C', 0), 150000) # Max 1.5L
        dec_80d = deductions.get('80D', 0)
        dec_80tta = deductions.get('80TTA', 0)
        
        total_deduction_via = dec_80c + dec_80d + dec_80tta
        
        total_deductions = standard_deduction + professional_tax + total_deduction_via
        
        taxable_income = max(0, income - total_deductions)
        
        limit1 = 250000
        if age >= 60: limit1 = 300000
        if age >= 80: limit1 = 500000
        
        calculated_tax = 0
        breakdown = []
        
        # Slab 1
        if taxable_income > limit1:
            taxable_amount = min(taxable_income, 500000) - limit1
            slab_tax = taxable_amount * 0.05
            calculated_tax += slab_tax
            breakdown.append({"slab": f"₹{limit1/100000}L - ₹5L", "rate": "5%", "tax": slab_tax})
            
        # Slab 2
        if taxable_income > 500000:
            taxable_amount = min(taxable_income, 1000000) - 500000
            slab_tax = taxable_amount * 0.20
            calculated_tax += slab_tax
            breakdown.append({"slab": "₹5L - ₹10L", "rate": "20%", "tax": slab_tax})
            
        # Slab 3
        if taxable_income > 1000000:
            taxable_amount = taxable_income - 1000000
            slab_tax = taxable_amount * 0.30
            calculated_tax += slab_tax
            breakdown.append({"slab": "> ₹10L", "rate": "30%", "tax": slab_tax})
            
        # Rebate 87A (Old Regime limit is 5L)
        if taxable_income <= 500000:
             calculated_tax = 0
             
        cess = calculated_tax * 0.04
        total_tax = calculated_tax + cess
        
        return {
            "regime": "Old Regime",
            "gross_income": income,
            "deductions_breakdown": {
                "Standard Deduction": standard_deduction,
                "Professional Tax": professional_tax,
                "80C": dec_80c,
                "80D": dec_80d,
                "80TTA": dec_80tta
            },
            "total_deductions": total_deductions,
            "taxable_income": taxable_income,
            "tax_breakdown": breakdown,
            "cess": cess,
            "total_tax": total_tax
        }
