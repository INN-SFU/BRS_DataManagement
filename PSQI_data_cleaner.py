import pandas as pd
import re
from datetime import datetime
import sys

# Ensure the script has the necessary command-line arguments
if len(sys.argv) < 3:
    print("Usage: python PSQI_data_cleaner.py </path/to/downloaded_PSQI-summary_folder> <name-of-PSQI-file.csv>")
    sys.exit(1)

folder_path = sys.argv[1]
file_name = sys.argv[2]

IDs_correction_rules = [

    {
        "wrong_id": 'BRS0012',
        "correct_id":'BRS0011',
        "registered_date": "",
        "recorded_date": "12/02/2024 13:07:33",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0072',
        "correct_id":'BRS0074',
        "registered_date": "",
        "recorded_date": "02/27/2025 11:37:56",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0262',
        "correct_id":'BRS0162',
        "registered_date": "30/04/2025",
        "recorded_date": "",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0533',
        "correct_id":'BRS0553',
        "registered_date": "12/12/2025",
        "recorded_date": "",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0000',
        "correct_id":'BRS0575',
        "registered_date": "02/04/2026",
        "recorded_date": "",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0721',
        "correct_id":'BRS0654',
        "registered_date": "",
        "recorded_date": "7/2/2026  12:23:44",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0756',
        "correct_id":'BRS0768',
        "registered_date": "",
        "recorded_date": "7/9/2026  12:21:20",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS1234',
        "correct_id":'BRS0780',
        "registered_date": "",
        "recorded_date": "7/16/2026  11:09:53",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0675',
        "correct_id":'BRS0875',
        "registered_date": "",
        "recorded_date": "09/02/2026  12:52:28",
        "reason": "Typo in registered ID",
    },

    {
        "wrong_id": 'BRS0000',
        "correct_id":'BRS0569',
        "registered_date": "",
        "recorded_date": "01/20/2026  17:14:36",
        "reason": "Typo in registered ID",
    }
]


def normalize_ids(value: str) -> str:
    return (
        str(value)
        .strip()
        .upper()
        .replace(" ", "")
    )


def apply_correct_id(df, id_col='QID1', date_col='QID2', date_format='%d/%m/%Y', Rdate_col='RecordedDate', dateT_format='%d/%m/%Y %H:%M:%S %p'):
    df = df.copy()
    
    df["raw_id"] = df[id_col].astype(str)

    df["fixed_id"] = df[id_col].apply(normalize_ids)

    df["id_resolution_reason"] = "original"

    #df[date_col] = pd.to_datetime(df[date_col], dayfirst=True, errors="coerce").dt.normalize()

    df[Rdate_col] = pd.to_datetime(df[Rdate_col], errors="coerce")

    for rule in IDs_correction_rules:
        
        if rule["recorded_date"] == "":
            rule_date = pd.to_datetime(rule["registered_date"], dayfirst=True).normalize()
            temp_date_col = date_col
        else:
            rule_date = pd.to_datetime(rule["recorded_date"])
            temp_date_col = Rdate_col

        print(f"Wrong ID: {rule["wrong_id"]}")
        print(f"Correct ID: {rule["correct_id"]}")
        print(f"Date: {rule["registered_date"]}")
        print(f"Recorded Date: {rule["recorded_date"]}")

        mask = (
            (df[id_col] == normalize_ids(rule["wrong_id"])) &
            (df[temp_date_col] == rule_date)
        )

        print(df[mask])

        df.loc[mask, "fixed_id"] = normalize_ids(rule["correct_id"])
        df.loc[mask, "id_resolution_reason"] = rule["reason"]

    # df[date_col] = df[date_col].dt.strftime(date_format)

    return df

# Define a function to check if a participant ID follows the correct format
def is_valid_participant_id(participant_id):
    # Ensure the ID is a string and matches the correct format
    if isinstance(participant_id, str):  # Only apply the regex if it's a string
        return bool(re.match(r'^BRS[0-1]\d{3}$', participant_id))
    return False

try:

    # Load the CSV file into a pandas DataFrame with the correct encoding
    file_path = folder_path + '/' + file_name
    df = pd.read_csv(file_path, encoding='ISO-8859-1', skiprows=[1,2])  # Try 'ISO-8859-1' encoding
    print(f"Initial number of rows: {len(df)}")

    fixed_df = apply_correct_id(df)

    print(fixed_df.columns.tolist())

    export_df = fixed_df.copy()
    export_df['QID1'] = export_df['fixed_id']

    export_df = export_df.drop(columns=['raw_id','fixed_id', 'id_resolution_reason'])

    # List of IDs to be excluded
    excluded_IDs = ['BRS0197', 'BRS0307', 'BRS0376', 'BRS1004', 'BRS1900']

    # Remove rows with invalid participant IDs
    export_df = export_df[export_df.iloc[:, 10].apply(is_valid_participant_id)]  # Column 11 is index 10 in Python
    print(f"After removing invalid participant IDs: {len(export_df)}")

    # Remove rows that match with excluded IDs
    export_df = export_df[~export_df.iloc[:, 10].isin(excluded_IDs)].reset_index(drop=True)
    print(f"After excluded participant IDs: {len(export_df)}")

    # Remove rows with participant ID "BRS0000"
    export_df = export_df[export_df.iloc[:, 10] != 'BRS0000']
    print(f"After removing BRS0000: {len(export_df)}")

    # Remove rows with participant ID "BRS9999"
    export_df = export_df[export_df.iloc[:, 10] != 'BRS9999']
    print(f"After removing BRS9999: {len(export_df)}")

    export_df = export_df[export_df.iloc[:, 10] != 'BRS1234']  # Apply the filtering function row-wise
    print(f"After filtering BRS1234: {len(export_df)}")

    clean_df = export_df.sort_values(["QID1", "Progress", "RecordedDate"], ascending=[True, True, True]).drop_duplicates("QID1", keep="last")

    clean_df = clean_df.drop(columns=clean_df.columns[:10])
    
    # Save cleaned data to a new TSV file with UTF-8 encoding
    output_file = file_path.replace(".csv", ".tsv")
    clean_df.to_csv(output_file, sep="\t", index=False, encoding="utf-8")

    print(f"New PSQI tsv file has been created with the cleaned data: {output_file}")

except Exception as e:
    print(f"An error occurred: {e}")