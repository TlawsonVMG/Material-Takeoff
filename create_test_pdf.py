# ================================
# Test Blueprint PDF Generator
# ================================

from reportlab.pdfgen import canvas

def create_test_blueprint():
    c = canvas.Canvas("test_blueprint.pdf")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 780, "Residential Roof Blueprint - Test")

    c.setFont("Helvetica", 12)
    c.drawString(50, 720, "Section 1: Gable Roof")
    c.drawString(50, 700, "Length: 40 ft")
    c.drawString(50, 680, "Width: 30 ft")
    c.drawString(50, 660, "Pitch: 6")

    c.drawString(50, 620, "Section 2: Hip Roof")
    c.drawString(50, 600, "Length: 20 ft")
    c.drawString(50, 580, "Width: 15 ft")
    c.drawString(50, 560, "Pitch: 4")

    c.drawString(50, 520, "Section 3: Shed Roof")
    c.drawString(50, 500, "Length: 10 ft")
    c.drawString(50, 480, "Width: 12 ft")
    c.drawString(50, 460, "Pitch: 3")

    c.save()
    print("Test blueprint PDF created: test_blueprint.pdf")

create_test_blueprint()# ================================
# Test Blueprint PDF Generator
# ================================

from reportlab.pdfgen import canvas

def create_test_blueprint():
    c = canvas.Canvas("test_blueprint.pdf")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, 780, "Residential Roof Blueprint - Test")

    c.setFont("Helvetica", 12)
    c.drawString(50, 720, "Section 1: Gable Roof")
    c.drawString(50, 700, "Length: 40 ft")
    c.drawString(50, 680, "Width: 30 ft")
    c.drawString(50, 660, "Pitch: 6")

    c.drawString(50, 620, "Section 2: Hip Roof")
    c.drawString(50, 600, "Length: 20 ft")
    c.drawString(50, 580, "Width: 15 ft")
    c.drawString(50, 560, "Pitch: 4")

    c.drawString(50, 520, "Section 3: Shed Roof")
    c.drawString(50, 500, "Length: 10 ft")
    c.drawString(50, 480, "Width: 12 ft")
    c.drawString(50, 460, "Pitch: 3")

    c.save()
    print("Test blueprint PDF created: test_blueprint.pdf")

create_test_blueprint()