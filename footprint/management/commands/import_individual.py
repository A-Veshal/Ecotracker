from django.core.management.base import BaseCommand
from django.utils import timezone
from footprint.models import FootprintEntry
import pandas as pd
import json

class Command(BaseCommand):
    help = "Robust import for Carbon Emission CSV into FootprintEntry"

    def add_arguments(self, parser):
        parser.add_argument("csv_path", type=str, help="Path to the CSV file")

    def handle(self, *args, **options):
        csv_path = options["csv_path"]
        self.stdout.write(f"📄 Reading dataset from: {csv_path}")

        df = pd.read_csv(csv_path)
        list_columns = ["Cooking_With"]  # Add any other list-like columns here
        clean_rows = []

        for idx, row in df.iterrows():
            clean_metadata = {}
            skip_row = False

            for col, val in row.items():
                if pd.isna(val):
                    clean_metadata[col] = None
                elif col in list_columns:
                    try:
                        clean_metadata[col] = json.loads(str(val).replace("'", '"'))
                    except:
                        skip_row = True
                        break
                else:
                    clean_metadata[col] = str(val)

            if not skip_row:
                clean_rows.append((clean_metadata, float(row["CarbonEmission"])))

        self.stdout.write(f"✅ Total valid rows: {len(clean_rows)}")

        for metadata, co2 in clean_rows:
            FootprintEntry.objects.create(
                entry_type="individual",
                co2_kg=co2,
                metadata=metadata,
                raw_text=json.dumps(metadata, indent=2),
                timestamp=timezone.now()
            )

        self.stdout.write(self.style.SUCCESS("✅ Import completed successfully!"))
