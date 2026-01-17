import pandas as pd

try:
    df = pd.read_csv('output/zone_risk_output.csv')
    print("--- Unique States ---")
    states = sorted(df['state'].astype(str).unique())
    for s in states:
        print(f"'{s}'")

    print("\n--- Unique Districts (Sample of problematic ones) ---")
    # Just printing total count and maybe a few weird ones (containing numbers)
    districts = sorted(df['district'].astype(str).unique())
    problematic_districts = [d for d in districts if any(char.isdigit() for char in d) or len(d) < 3]
    print(f"Total Unique Districts: {len(districts)}")
    print("Potentially problematic districts:")
    for d in problematic_districts:
        print(f"'{d}'")
        
except Exception as e:
    print(e)
