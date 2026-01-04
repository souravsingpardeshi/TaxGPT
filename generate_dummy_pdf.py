from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

def create_dummy_form16(filename):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 50, "FORM NO. 16")
    c.setFont("Helvetica", 12)
    c.drawString(200, height - 70, "[Part B]")
    
    # Employer/Employee Details
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 120, "Name and Address of Employer:")
    c.drawString(50, height - 135, "Tech Solutions India Pvt Ltd")
    c.drawString(50, height - 150, "Bangalore, Karnataka")
    
    c.drawString(350, height - 120, "Name and Designation of Employee:")
    c.drawString(350, height - 135, "Arjun Kumar")
    c.drawString(350, height - 150, "Senior Software Engineer")

    # Financial Details
    y = height - 200
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Details of Salary Paid and any other income and tax deducted")
    y -= 30
    
    c.setFont("Helvetica", 10)
    data = [
        ("1. Gross Salary", "15,00,000"),
        ("   (a) Salary as per provisions contained in section 17(1)", "15,00,000"),
        ("   (b) Value of perquisites u/s 17(2)", "0"),
        ("   (c) Profits in lieu of salary u/s 17(3)", "0"),
        ("", ""),
        ("2. Less: Allowances to the extent exempt u/s 10", "0"),
        ("   (a) Travel Concession/Assistance", "0"),
        ("   (b) House Rent Allowance", "0"),
        ("", ""),
        ("3. Balance (1-2)", "15,00,000"),
        ("", ""),
        ("4. Deductions:", ""),
        ("   (a) Standard Deduction u/s 16(ia)", "50,000"),
        ("   (b) Professional Tax", "2,400"),
        ("", ""),
        ("5. Income chargeable under the head 'Salaries' (3-4)", "14,47,600"),
        ("", ""),
        ("6. Any other income reported by the employee", "20,000"),
        ("   (Interest on Savings Bank Account)", ""),
        ("", ""),
        ("7. Gross Total Income (5+6)", "14,67,600"),
        ("", ""),
        ("8. Deductions under Chapter VI-A", ""),
        ("   (a) 80C (Life Insurance, PF, PPF, etc.)", "1,50,000"),
        ("   (b) 80D (Medical Insurance Premium)", "25,000"),
        ("   (c) 80TTA (Interest on Savings Account)", "10,000"),
        ("", ""),
        ("9. Total Deductions", "1,85,000"),
        ("", ""),
        ("10. Total Income (7-9)", "12,82,600"),
        ("", ""),
        ("11. Tax Payable", "Calculating..."),
    ]

    for item in data:
        label, value = item
        c.drawString(50, y, label)
        if value:
            c.drawString(450, y, value)
        y -= 20

    c.save()
    print(f"Created {filename}")

if __name__ == "__main__":
    os.makedirs("documents", exist_ok=True)
    create_dummy_form16("documents/dummy_form16.pdf")
