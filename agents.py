import openai
from prompts import CHECKR_PROMPT, DECISION_MAKER_SIM_PROMPT, NEWSLETTER_GENERATOR, DATA

openai.api_key = "OPEN_API_KEY"


def generate_newsletters(feedback, initial_email, company_description, data=DATA):
  try:
    response = openai.ChatCompletion.create(
        model="gpt-4", 
        messages=[
          {
            "role": "system",
            "content": NEWSLETTER_GENERATOR }, 
          { "role": "user", "content": (
              f"Company Description:\n{company_description}\n\n"
              f"Relevant company data and videos to incorporate:\n{data}\n\n"
              f"Previous Email Attempt:\n{initial_email}\n\n"
              f"Feedback from Decision Maker:\n{feedback}\n\n"
              "Now write the updated outreach newsletter."
          )}
        ],
        max_tokens=1000,
        temperature=0.5)
    return response.choices[0].message.content.strip()
  except Exception as e:
    print("❌ OpenAI API error:", e)
    return "⚠️ Failed to summarize job."

def generate_decsion_maker(outreach, company_context):

  prompt = DECISION_MAKER_SIM_PROMPT.format(company_context=company_context)

  try:
    response = openai.ChatCompletion.create(
        model="gpt-4",  
        messages=[{
            "role":"system",
            "content": prompt
        }, {
            "role":"user",
            "content":outreach
        }],
        max_tokens=250,
        temperature=0.5)
    return response.choices[0].message.content.strip()
  except Exception as e:
    print("❌ OpenAI API error:", e)
    return "⚠️ Failed to summarize job."

def generate_sales_prompt(target_company_description, job_description=None):
  print("Loading Simple Outbound Example")
  try:
    user_prompt = (
        f"Target Company Description:\n{target_company_description}\n\n"  "Based on the above, generate a personalized, persuasive, and context-aware message showing how Checkr’s background check, identity verification, and hiring compliance tools can help the company improve hiring, reduce risk, and scale with confidence. "
      "Keep it short (under 200 words), and use a confident, helpful tone as if you were doing cold outbound."
    )

    if job_description:
      user_prompt += (
        f"Job Description:\n{job_description}\n\n"

      )

    response = openai.ChatCompletion.create(
          model="gpt-4",
          messages=[
              {
                  "role": "system",
                  "content": CHECKR_PROMPT
              },
              {
                  "role": "user",
                  "content": user_prompt
              }
          ],
          temperature=0.7,
          max_tokens=500
      )
    return response.choices[0].message.content.strip()
  except Exception as e:
      print("❌ OpenAI API error:", e)
      return "⚠️ Failed to generate prompt."
