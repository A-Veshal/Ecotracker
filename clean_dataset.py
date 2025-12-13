import pandas as pd
import json

# Path to original CSV
input_path = r"C:\Users\avesh\ecotrackr\Carbon Emission.csv"
df = pd.read_csv(input_path)

print(f"Original rows: {len(df)}")

# Drop rows with missing or invalid CarbonEmission
df = df.dropna(subset=["CarbonEmission"])
df = df[df["CarbonEmission"].apply(lambda x: str(x).replace('.', '', 1).isdigit())]

# Fix list-like columns (replace single quotes with double quotes)
list_columns = ["Cooking_With"]  # add more if needed
for col in list_columns:
    df[col] = df[col].astype(str).replace("'", '"', regex=True)

# Optional: drop duplicates
df = df.drop_duplicates()

# Save cleaned CSV
output_path = r"C:\Users\avesh\ecotrackr\Carbon_Emission_Cleaned.csv"
df.to_csv(output_path, index=False)

print(f"✅ Cleaned dataset saved: {output_path}")
print(f"✅ Cleaned rows count: {len(df)}")
