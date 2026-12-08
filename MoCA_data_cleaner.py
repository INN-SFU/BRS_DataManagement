import pandas as pd
import re
from datetime import datetime
import sys

# Ensure the script has the necessary command-line arguments
if len(sys.argv) < 3:
    print("Usage: python MoCA_data_cleaner.py </path/to/downloaded_MoCA-summary_folder> <name-of-MoCA-file.csv>")
    sys.exit(1)

folder_path = sys.argv[1]
file_name = sys.argv[2]

IDs_correction_rules = [

    {
        "wrong_id": "-",
        "correct_id": "BRS0174",
        "registered_date": "05/08/2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0194",
        "registered_date": "26-05-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0198",
        "registered_date": "27-05-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0241",
        "registered_date": "16-06-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0243",
        "registered_date": "18-06-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0277",
        "registered_date": "30-06-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0469",
        "registered_date": "29-10-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0478",
        "registered_date": "11/12/2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0550",
        "registered_date": "16-12-2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "BRS0533",
        "correct_id": "BRS0553",
        "registered_date": "12/12/2025",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "-",
        "correct_id": "BRS0714",
        "registered_date": "17-07-2026",
        "reason": "MoCA app did not register the ID",
    },

    {
        "wrong_id": "BRS0922",
        "correct_id": "BRS0928",
        "registered_date": "09/03/2026",
        "reason": "Typo in registered ID",
    }
    
]

# Function to standardize date field from MoCA csv file
def parse_mixed_date(date_str):
    if pd.isna(date_str):
        return pd.NaT

    date_str = str(date_str).strip()

    try:
        if "-" in date_str:
            # dd-mm-yyyy
            return pd.to_datetime(date_str, format="%d-%m-%Y")
        elif "/" in date_str:
            # mm/dd/yyyy
            return pd.to_datetime(date_str, format="%m/%d/%Y")
        else:
            return pd.NaT
    except ValueError:
        return pd.NaT

# Define a function to TBA
def apply_correct_id(df, id_col='Institute File number', date_col='Test Upload Date', date_format='"%d-%m-%Y"'):
    df = df.copy()
    
    df["raw_id"] = df[id_col].astype(str)

    df["fixed_id"] = df[id_col].astype(str)

    df["id_resolution_reason"] = "original"

    #df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    print(df[date_col])

    for rule in IDs_correction_rules:
        rule_date = pd.to_datetime(rule["registered_date"], errors="coerce")

        print(f"Wrong ID: {rule["wrong_id"]}")
        print(f"Correct ID: {rule["correct_id"]}")
        print(f"Date: {rule_date}")

        mask = (
            (df[id_col] == rule["wrong_id"]) &
            (df[date_col] == rule_date)
        )

        print(df[mask])

        df.loc[mask, "fixed_id"] = rule["correct_id"]
        df.loc[mask, "id_resolution_reason"] = rule["reason"]

    #df[date_col] = df[date_col].dt.strftime(date_format)

    return df

# Define a function to check if a participant ID follows the correct format
def is_valid_participant_id(participant_id):
    # Ensure the ID is a string and matches the correct format
    if isinstance(participant_id, str):  # Only apply the regex if it's a string
        return bool(re.match(r'^BRS[0-1]\d{3}$', participant_id))
    return False

try: 
    # Define the cutoff date for your study
    cutoff_date = datetime(2024, 10, 23)

    # Read the CSV file into a pandas DataFrame
    file_path = folder_path + '/' + file_name
    df = pd.read_csv(file_path)

    print(df[df['Institute File number'] == '-'])

    # Apply functon to your date column
    df['Test Upload Date'] = df['Test Upload Date'].apply(parse_mixed_date)

    # Ensure the date column is in datetime format
    df['Test Date'] = pd.to_datetime(df.iloc[:, 3], format='%d-%m-%Y')

    # Delete unnecessary spaces at the beginning of IDs
    df['Institute File number'] = df['Institute File number'].str.strip()

    # Remove 'sub-' part of the id, if exists
    df['Institute File number'] = df['Institute File number'].str.replace('sub-', '')

    # Filter out rows with a test date before the cutoff date
    filtered_df = df[df['Test Date'] >= cutoff_date]
    print(f"Before removing excluded participant IDs: {len(filtered_df)}")

    filtered_df = apply_correct_id(filtered_df)

    print(filtered_df.columns.tolist())
    
    export_df = filtered_df.copy()
    export_df['Institute File number'] = export_df['fixed_id']
    export_df = export_df.drop(columns=export_df.columns[39:])

    # List of IDs to be removed
    excluded_IDs = ['BRS0000', 'BRS1234','BRS0197', 'BRS0307', 'BRS0376', 'BRS0707', 'BRS0795', 'BRS0838']

    # Remove rows that match with excluded IDs
    export_df = export_df[~export_df['Institute File number'].isin(excluded_IDs)].reset_index(drop=True)

    # Remove rows with invalid participant IDs
    final_df = export_df[export_df.iloc[:, 2].apply(is_valid_participant_id)]  # Column 3 is index 2 in Python
    print(f"After removing invalid and excluded participant IDs: {len(final_df)}")

    # Save to TSV with UTF-8 encoding
    output_file = file_path.replace(".csv", ".tsv")
    final_df.to_csv(output_file, sep="\t", index=False, encoding="utf-8")

    print(f"The filtered data has been saved as a TSV: {output_file}")

    print(f"The original file has been updated with the filtered data: {file_path}")

except Exception as e:
    print(f"An error occurred: {e}")