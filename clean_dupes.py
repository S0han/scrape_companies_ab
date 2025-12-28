import os
from collections import Counter

# Paths
extracted_folder = "extracted"
output_folder = "outputs"
dupe_folder = "output_dupe"

# Create folders
os.makedirs(output_folder, exist_ok=True)
os.makedirs(dupe_folder, exist_ok=True)

# Read all lines from extracted files
lines = []
for filename in os.listdir(extracted_folder):
    if filename.endswith(".txt"):
        path = os.path.join(extracted_folder, filename)
        with open(path, "r", encoding="utf-8") as f:
            lines.extend(line.strip() for line in f if line.strip())

# Count occurrences
counts = Counter(lines)

# All unique companies (no repeats)
all_unique_companies = sorted(set(lines))

# Duplicate companies
duplicate_companies = sorted([line for line, c in counts.items() if c > 1])

# Function to get incremented filename
def get_incremented_filename(folder, base_name):
    i = 1
    while True:
        fname = os.path.join(folder, f"{base_name}{i if i > 1 else ''}.txt")
        if not os.path.exists(fname):
            return fname
        i += 1

# Write all unique companies
with open(get_incremented_filename(output_folder, "output"), "w", encoding="utf-8") as f:
    f.writelines(line + "\n" for line in all_unique_companies)

# Write duplicate companies
with open(get_incremented_filename(dupe_folder, "dupes"), "w", encoding="utf-8") as f:
    f.writelines(line + "\n" for line in duplicate_companies)

print(f"Saved {len(all_unique_companies)} total companies to outputs/")
print(f"Saved {len(duplicate_companies)} duplicate companies to output_dupe/")
