import json
from src.data_process.config import OUTPUT_FILE



'''
save to json file for all info from 500 pdfs 
'''
def output_json(records):

     # Create data directory if it doesn't exist
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Save all interviews into one JSON file
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=2
        )
    
    print(f"Output file: {OUTPUT_FILE.resolve()} saved")

