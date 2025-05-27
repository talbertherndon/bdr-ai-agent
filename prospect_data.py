import os
import re
import gspread
from oauth2client.service_account import ServiceAccountCredentials

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]
creds = ServiceAccountCredentials.from_json_keyfile_name(
    "credentials.json", scope)
client = gspread.authorize(creds)

# Load sheet
spreadsheet = client.open_by_key(
    "1Vo-7qG0DbcaBZ8CHJMEuqeBMkBO6SA1QifWfCLFHt58")
sheet = spreadsheet.sheet1


def get_last_seen_row():
  if os.path.exists("last_row.txt"):
    with open("last_row.txt", "r") as f:
      return int(f.read().strip())
  return 1  # Assuming headers are on row 1

def set_last_seen_row(row_num):
  with open("last_row.txt", "w") as f:
    f.write(str(row_num))


def parse_linkedin_digest(raw_text):
  # Split the entire message by the separator
  job_sections = raw_text.split(
      "---------------------------------------------------------")
  parsed_jobs = []

  for section in job_sections:
    lines = [
        line.strip() for line in section.strip().split("\n") if line.strip()
    ]
    if not lines:
      continue

    job = {
        "title": None,
        "company": None,
        "location": None,
        "apply_link": None
    }

    for i, line in enumerate(lines):
      # Find view job link
      if line.startswith("View job:"):
        job["apply_link"] = line.replace("View job:", "").strip()
      # Try capturing title, company, and location in order
      elif not job["title"]:
        job["title"] = line
      elif not job["company"]:
        job["company"] = line
      elif not job["location"]:
        job["location"] = line

    # Only add if a job link is found
    if job["apply_link"]:
      parsed_jobs.append(job)

  return parsed_jobs


def extract_job_id_from_url(url):
  match = re.search(r'/view/(\d+)/', url)
  return match.group(1) if match else None

