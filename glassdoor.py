from rapidfuzz import fuzz
import unicodedata
import re
import os

exclude_keywords = ["consult", "recruit", "hr", "software", "it", "agency", "staff", "hire", "job", "randstad"]

def normalize(text):
    text = text.lower()
    text = ''.join(c for c in unicodedata.normalize('NFD', text)
                   if unicodedata.category(c) != 'Mn')
    return text

# Read file
with open("companies.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Capture lines after "Logo"
pattern = re.compile(r"Logo\s*\n([^\n]+)", re.IGNORECASE)
matches = pattern.findall(text)

# Filter using fuzzy matching
threshold = 80  # similarity threshold (0-100)
companies = []
for company in matches:
    normalized = normalize(company)
    if all(fuzz.partial_ratio(normalized, kw) < threshold for kw in exclude_keywords):
        companies.append(company.strip())

# Determine filename
base_name = "extracted"
ext = ".txt"
file_num = 1
filename = f"{base_name}{ext}"
while os.path.exists(filename):
    file_num += 1
    filename = f"{base_name}{file_num}{ext}"

# Save filtered companies
with open(filename, "w", encoding="utf-8") as f:
    for company in companies:
        f.write(company + "\n")

print(f"Extracted {len(companies)} companies to {filename}")
