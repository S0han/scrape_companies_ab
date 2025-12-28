import re
import os
import unicodedata
from rapidfuzz import fuzz

# Keyword stems to exclude (any form/variation)
exclude_keywords = ["consult", "recruit", "hr", "software", "it", "agency", "staff", "hire", "job", "randstad", "rockwell"]

# Fuzzy matching threshold (0-100)
threshold = 80

# Folder to store outputs
output_folder = "extracted"
os.makedirs(output_folder, exist_ok=True)

# Read the input file
with open("companies.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Capture lines immediately after "Logo"
pattern = re.compile(r"Logo\s*\n([^\n]+)", re.IGNORECASE)
matches = pattern.findall(text)

def normalize(text):
    """Lowercase and remove accents for consistent matching"""
    text = text.lower()
    text = ''.join(c for c in unicodedata.normalize('NFD', text)
                   if unicodedata.category(c) != 'Mn')
    return text

# Filter using fuzzy matching
companies = []
for company in matches:
    normalized = normalize(company)
    if all(fuzz.partial_ratio(normalized, kw) < threshold for kw in exclude_keywords):
        companies.append(company.strip())

# Determine filename inside the extracted folder
base_name = "extracted"
ext = ".txt"
file_num = 1
filename = os.path.join(output_folder, f"{base_name}{ext}")
while os.path.exists(filename):
    file_num += 1
    filename = os.path.join(output_folder, f"{base_name}{file_num}{ext}")

# Save filtered companies
with open(filename, "w", encoding="utf-8") as f:
    for company in companies:
        f.write(company + "\n")

print(f"Extracted {len(companies)} companies to {filename}")
