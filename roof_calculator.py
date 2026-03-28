# ================================
# Roof Material Takeoff Calculator
# Phase 3 - Ice & Water Shield
# ================================

import csv
import os
import math
import pdfplumber
import re


def get_pitch_factor(pitch):
    """Calculate pitch multiplier for slope adjustment."""
    return (1 + (pitch / 12) ** 2) ** 0.5


def gable_roof_area(length, width, pitch):
    """Two sloped sides meeting at a central ridge."""
    return length * width * get_pitch_factor(pitch)


def hip_roof_area(length, width, pitch):
    """Four sloped sides all meeting at the top."""
    return length * width * get_pitch_factor(pitch) * 1.05


def shed_roof_area(length, width, pitch):
    """Single sloped surface."""
    return length * width * get_pitch_factor(pitch)


def get_section_area(roof_type, length, width, pitch):
    """Return area based on roof type."""
    roof_type = roof_type.strip().capitalize()
    if roof_type == "Gable":
        return gable_roof_area(length, width, pitch)
    elif roof_type == "Hip":
        return hip_roof_area(length, width, pitch)
    elif roof_type == "Shed":
        return shed_roof_area(length, width, pitch)
    else:
        print(f"  Unknown roof type '{roof_type}', skipping.")
        return None


def calculate_ice_and_water(roof_type, length, width, eave_depth=3):
    """Calculate ice and water shield area based on roof type and eave depth."""
    roof_type = roof_type.strip().capitalize()

    if roof_type == "Gable":
        # Two eave sides (width sides)
        iw_area = 2 * width * eave_depth
    elif roof_type == "Hip":
        # All four sides are eaves
        iw_area = (2 * width * eave_depth) + (2 * length * eave_depth)
    elif roof_type == "Shed":
        # One eave side (width side)
        iw_area = width * eave_depth
    else:
        iw_area = 0

    return iw_area


def calculate_materials(total_area, total_perimeter, total_iw_area, waste_factor=0.10):
    """Calculate materials needed based on total roof area and perimeter."""
    total_area_with_waste = total_area * (1 + waste_factor)
    squares = total_area_with_waste / 100

    # Roofing nails: 450 nails per square
    roofing_nails = math.ceil(squares * 450)

    # Button cap nails: 1 nail per sq ft of total area
    button_cap_nails = math.ceil(total_area)

    # Drip edge: perimeter divided by 10 ft sticks, rounded up
    drip_edge_sticks = math.ceil(total_perimeter / 10)

    # Ice and water shield: rolls cover 200 sq ft each, rounded up
    iw_rolls = math.ceil(total_iw_area / 200)

    return {
        "Total Roof Area (sq ft)": round(total_area_with_waste, 2),
        "Roofing Squares": round(squares, 2),
        "Shingle Bundles": round(squares * 3, 1),
        "Underlayment Rolls": round(squares / 4, 1),
        "Ice & Water Shield Rolls (200 sq ft)": iw_rolls,
        "Ridge Cap Bundles": round(squares * 0.1, 1),
        "Roofing Nails (count)": roofing_nails,
        "Button Cap Nails (count)": button_cap_nails,
        "Drip Edge Sticks (10 ft)": drip_edge_sticks
    }


def get_roof_section():
    """Prompt user to enter one roof section and return its area and perimeter."""
    print("\n  Roof Types:")
    print("    1 - Gable")
    print("    2 - Hip")
    print("    3 - Shed")

    choice = input("  Select roof type (1/2/3): ").strip()

    roof_types = {"1": "Gable", "2": "Hip", "3": "Shed"}
    if choice not in roof_types:
        print("  Invalid selection, skipping this section.")
        return None, None, None, None

    roof_type = roof_types[choice]
    length = float(input(f"  Enter length for {roof_type} section (ft): "))
    width = float(input(f"  Enter width for {roof_type} section (ft): "))
    pitch = float(input(f"  Enter pitch for {roof_type} section (rise per 12 in): "))

    area = get_section_area(roof_type, length, width, pitch)
    perimeter = 2 * (length + width)
    iw_area = calculate_ice_and_water(roof_type, length, width)

    print(f"  Section area: {round(area, 2)} sq ft")
    print(f"  Section perimeter: {round(perimeter, 2)} ft")
    print(f"  Ice & Water Shield area: {round(iw_area, 2)} sq ft")
    return roof_type, area, perimeter, iw_area


def run_takeoff():
    """Run a full material takeoff for multiple roof sections manually."""
    print("\n=== New Roof Material Takeoff ===")
    print("Enter each roof section one at a time.\n")

    sections = []
    total_area = 0
    total_perimeter = 0
    total_iw_area = 0

    while True:
        section_num = len(sections) + 1
        print(f"\n--- Section {section_num} ---")

        roof_type, area, perimeter, iw_area = get_roof_section()

        if roof_type and area:
            sections.append({
                "section": section_num,
                "type": roof_type,
                "area": round(area, 2),
                "perimeter": round(perimeter, 2),
                "iw_area": round(iw_area, 2)
            })
            total_area += area
            total_perimeter += perimeter
            total_iw_area += iw_area

        another = input("\n  Add another section? (yes/no): ").strip().lower()
        if another not in ("yes", "y"):
            break

    if not sections:
        print("  No sections entered. Returning to menu.")
        return None, None

    materials = calculate_materials(total_area, total_perimeter, total_iw_area)

    print("\n========== SECTION SUMMARY ==========")
    for s in sections:
        print(f"  Section {s['section']} ({s['type']}): {s['area']} sq ft | Perimeter: {s['perimeter']} ft | I&W: {s['iw_area']} sq ft")
    print(f"\n  Combined Raw Area: {round(total_area, 2)} sq ft")
    print(f"  Combined Perimeter: {round(total_perimeter, 2)} ft")
    print(f"  Combined I&W Area: {round(total_iw_area, 2)} sq ft")

    print("\n========== TOTAL MATERIAL TAKEOFF ==========")
    for item, quantity in materials.items():
        print(f"  {item}: {quantity}")

    return sections, materials


def run_takeoff_from_csv():
    """Read roof sections from a CSV file and calculate materials."""
    filename = input("\n  Enter CSV filename (e.g. roof_sections.csv): ").strip()

    if not os.path.exists(filename):
        print(f"  File '{filename}' not found. Please check the filename and try again.")
        return None, None

    sections = []
    total_area = 0
    total_perimeter = 0
    total_iw_area = 0

    with open(filename, newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                roof_type = row["type"]
                length = float(row["length"])
                width = float(row["width"])
                pitch = float(row["pitch"])
                section_num = row["section"]

                area = get_section_area(roof_type, length, width, pitch)
                perimeter = 2 * (length + width)
                iw_area = calculate_ice_and_water(roof_type, length, width)

                if area:
                    sections.append({
                        "section": section_num,
                        "type": roof_type,
                        "area": round(area, 2),
                        "perimeter": round(perimeter, 2),
                        "iw_area": round(iw_area, 2)
                    })
                    total_area += area
                    total_perimeter += perimeter
                    total_iw_area += iw_area

            except (ValueError, KeyError) as e:
                print(f"  Skipping invalid row: {row} — Error: {e}")

    if not sections:
        print("  No valid sections found in the file.")
        return None, None

    materials = calculate_materials(total_area, total_perimeter, total_iw_area)

    print(f"\n========== CSV TAKEOFF: {filename} ==========")
    print("\n  Section Summary:")
    for s in sections:
        print(f"    Section {s['section']} ({s['type']}): {s['area']} sq ft | Perimeter: {s['perimeter']} ft | I&W: {s['iw_area']} sq ft")
    print(f"\n  Combined Raw Area: {round(total_area, 2)} sq ft")
    print(f"  Combined Perimeter: {round(total_perimeter, 2)} ft")
    print(f"  Combined I&W Area: {round(total_iw_area, 2)} sq ft")

    print("\n========== TOTAL MATERIAL TAKEOFF ==========")
    for item, quantity in materials.items():
        print(f"  {item}: {quantity}")

    return sections, materials


def run_takeoff_from_pdf():
    """Read roof sections from a blueprint PDF and calculate materials."""
    filename = input("\n  Enter PDF filename (e.g. test_blueprint.pdf): ").strip()

    if not os.path.exists(filename):
        print(f"  File '{filename}' not found. Please check the filename and try again.")
        return None, None

    sections = []
    total_area = 0
    total_perimeter = 0
    total_iw_area = 0

    with pdfplumber.open(filename) as pdf:
        full_text = ""
        for page in pdf.pages:
            full_text += page.extract_text() + "\n"

    current_type = None
    current_length = None
    current_width = None
    current_pitch = None
    section_num = 1

    for line in full_text.split("\n"):
        line = line.strip()

        if "Gable" in line:
            current_type = "Gable"
        elif "Hip" in line:
            current_type = "Hip"
        elif "Shed" in line:
            current_type = "Shed"

        length_match = re.search(r'Length[:\s]+(\d+\.?\d*)', line, re.IGNORECASE)
        width_match = re.search(r'Width[:\s]+(\d+\.?\d*)', line, re.IGNORECASE)
        pitch_match = re.search(r'Pitch[:\s]+(\d+\.?\d*)', line, re.IGNORECASE)

        if length_match:
            current_length = float(length_match.group(1))
        if width_match:
            current_width = float(width_match.group(1))
        if pitch_match:
            current_pitch = float(pitch_match.group(1))

        if current_type and current_length and current_width and current_pitch:
            area = get_section_area(current_type, current_length, current_width, current_pitch)
            perimeter = 2 * (current_length + current_width)
            iw_area = calculate_ice_and_water(current_type, current_length, current_width)

            if area:
                sections.append({
                    "section": section_num,
                    "type": current_type,
                    "area": round(area, 2),
                    "perimeter": round(perimeter, 2),
                    "iw_area": round(iw_area, 2)
                })
                total_area += area
                total_perimeter += perimeter
                total_iw_area += iw_area
                section_num += 1

            current_type = None
            current_length = None
            current_width = None
            current_pitch = None

    if not sections:
        print("  No valid sections found in the PDF.")
        return None, None

    materials = calculate_materials(total_area, total_perimeter, total_iw_area)

    print(f"\n========== PDF TAKEOFF: {filename} ==========")
    print("\n  Section Summary:")
    for s in sections:
        print(f"    Section {s['section']} ({s['type']}): {s['area']} sq ft | Perimeter: {s['perimeter']} ft | I&W: {s['iw_area']} sq ft")
    print(f"\n  Combined Raw Area: {round(total_area, 2)} sq ft")
    print(f"  Combined Perimeter: {round(total_perimeter, 2)} ft")
    print(f"  Combined I&W Area: {round(total_iw_area, 2)} sq ft")

    print("\n========== TOTAL MATERIAL TAKEOFF ==========")
    for item, quantity in materials.items():
        print(f"  {item}: {quantity}")

    return sections, materials


def display_last_results(sections, materials):
    """Display the most recent takeoff results."""
    if not sections or not materials:
        print("\n  No results yet. Please run a takeoff first.")
        return

    print("\n========== LAST TAKEOFF RESULTS ==========")
    print("\n  Section Summary:")
    for s in sections:
        print(f"    Section {s['section']} ({s['type']}): {s['area']} sq ft | Perimeter: {s['perimeter']} ft | I&W: {s['iw_area']} sq ft")

    print("\n  Material Totals:")
    for item, quantity in materials.items():
        print(f"    {item}: {quantity}")


def show_menu():
    """Display the main menu."""
    print("\n╔══════════════════════════════════════╗")
    print("║    Roof Material Takeoff Calculator  ║")
    print("╠══════════════════════════════════════╣")
    print("║  1 - Run New Takeoff (Manual)        ║")
    print("║  2 - Run Takeoff from CSV File       ║")
    print("║  3 - Run Takeoff from Blueprint PDF  ║")
    print("║  4 - View Last Results               ║")
    print("║  5 - Exit                            ║")
    print("╚══════════════════════════════════════╝")


def main():
    last_sections = None
    last_materials = None

    while True:
        show_menu()
        choice = input("\nSelect an option (1/2/3/4/5): ").strip()

        if choice == "1":
            last_sections, last_materials = run_takeoff()

        elif choice == "2":
            last_sections, last_materials = run_takeoff_from_csv()

        elif choice == "3":
            last_sections, last_materials = run_takeoff_from_pdf()

        elif choice == "4":
            display_last_results(last_sections, last_materials)

        elif choice == "5":
            print("\nExiting... Goodbye! 👷")
            break

        else:
            print("\n  Invalid option. Please choose 1, 2, 3, 4, or 5.")


main()