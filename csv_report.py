import csv

def write_csv_report(page_data, filename="report.csv"): # export page_data(dict from crawl.py, key = normalized url, value = page data dict) into csv file
    with open(filename, "w", newline="", encoding="utf-8") as file:
        fieldnames = ["page_url", "h1", "first_paragraph", "outgoing_link_urls", "image_urls"] # Define CSV columns
        writer = csv.DictWriter(file, fieldnames=fieldnames) # Create CSV writer
        writer.writeheader() # Write header row
        for page in page_data.values(): # Iterate thru each page (also a dict) and write data rows
            if page is None: # Skip None entries (failed crawls - no page data)
                continue
            row = { # Prepare row data
                "page_url": page["url"],
                "h1": page["h1"],
                "first_paragraph": page["first_paragraph"],
                "outgoing_link_urls": ";".join(page["outgoing_links"]),  # Join list values of outgoing_links with semicolons
                "image_urls": ";".join(page["image_urls"])  # Join list values of image_urls with semicolons
            }
            writer.writerow(row) # Write the row as prepared