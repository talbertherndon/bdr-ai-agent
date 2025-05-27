# Re-import necessary packages after code execution state reset
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import time
import os
import re
from html.parser import HTMLParser
import openai
import requests
import json
from agents import generate_sales_prompt, generate_decsion_maker, generate_newsletters
from prospect_data import get_last_seen_row, sheet, parse_linkedin_digest, set_last_seen_row, extract_job_id_from_url

# Set your OpenAI API key
openai.api_key = "OPENAI_API_KEY"


def save_outreach_bundle(folder, company_name, company_desc, job_description):
  # Ensure the folder exists
  os.makedirs(folder, exist_ok=True)

  # 1. Generate initial outreach
  outbound_response = generate_sales_prompt(company_desc, job_description)
  outreach_file = os.path.join(folder,
                               f"{company_name} - Initial Outreach.md")
  with open(outreach_file, "w", encoding="utf-8") as f:
    f.write(outbound_response)

  # 2. Generate decision-maker feedback
  feedback = generate_decsion_maker(outbound_response, company_desc)
  feedback_file = os.path.join(
      folder, f"{company_name} - Decision Maker Feedback.md")
  with open(feedback_file, "w", encoding="utf-8") as f:
    f.write(feedback)

  # 3. Generate newsletter-style email
  newsletter_response = generate_newsletters(
      feedback, outbound_response,
      company_desc)  # you can pass additional data if needed
  newsletter_file = os.path.join(folder,
                                 f"{company_name} - Newsletter Followup.md")
  with open(newsletter_file, "w", encoding="utf-8") as f:
    f.write(newsletter_response)

  # 4. Optional console logs
  print("✅ Outreach written to:", outreach_file)
  print("✅ Feedback written to:", feedback_file)
  print("✅ Newsletter written to:", newsletter_file)

  return outreach_file, feedback_file, newsletter_file


def run_deep_research(job_id, company_name):
  # Step 3: Only create file if it doesn't already exist
  folder = f"deep_research/{company_name}"

  if not os.path.exists(folder):
    os.makedirs(folder)

  filename = os.path.join(folder, f"{job_id}_linkedin_report.json")

  if not os.path.exists(filename):
    url = "https://linkedin-data-api.p.rapidapi.com/get-job-details"

    querystring = {"id": job_id}

    headers = {
        "x-rapidapi-key": "59332779abmshb4326fb6f2cdbfap172ed6jsnd1cc133acdf4",
        "x-rapidapi-host": "linkedin-data-api.p.rapidapi.com"
    }

    response = requests.get(url, headers=headers, params=querystring)
    data = response.json()

    with open(filename, 'w', encoding='utf-8') as f:
      f.write(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"✅ Report created at: {filename}")
  else:
    print(f"📁 Report already exists: {filename}")

  with open(filename, 'r', encoding='utf-8') as f:
    content = json.load(f)
  try:
    data = content["data"]
    if data is None:
      return None
    job_title = data.get("title", "N/A")
    job_desc = data.get("description", "")
    company = data.get("company", "")
    company_name = company.get("name", "N/A")
    company_desc = company.get("description", "")
    location = data.get("location", "N/A")
    apply_link = data.get("applyMethod", {}).get("companyApplyUrl",
                                                 data.get("url", "N/A"))

    print("📌 Job:", job_title)
    print("🏢 Company:", company_name)
    print("📍 Location:", location)
    print("🔗 Apply:", apply_link)
    save_outreach_bundle(folder, company_name, company_desc, job_desc)
  except KeyError as e:
    print("❌ Error extracting data:", e)
  return filename


# --- Check for new jobs ---
def check_for_new_jobs():
  last_row = get_last_seen_row()
  all_rows = sheet.get_all_values()
  new_rows = all_rows[last_row:]

  if new_rows:
    print(f"\n🔔 Detected {len(new_rows)} new job(s):")
    for row in new_rows:
      if len(row) > 4:
        raw_text = row[4]
        jobs = parse_linkedin_digest(raw_text)
        for job in jobs[:2]:
          # print("Job Found:", job, "\n")
          job_id = extract_job_id_from_url(job["apply_link"])
          if job_id:
            print(job_id)
            run_deep_research(job_id, job["company"])
          else:
            print("❌ Could not extract job ID.")
    set_last_seen_row(len(all_rows))
  else:
    print("✅ No new jobs detected.")



print("🔄 Watching for new job postings in Google Sheet...")


while True:
  check_for_new_jobs()
  time.sleep(30)  # Check every 30 seconds