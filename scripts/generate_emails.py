import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
import os

from scripts.email_templates import INITIAL_EMAIL_TEMPLATE, FOLLOW_UP_EMAIL_TEMPLATE

load_dotenv()

DATA_PATH = Path("data/leads.csv")
OUTPUT_CSV_PATH = Path("output/personalized_leads.csv")
OUTPUT_TXT_PATH = Path("output/generated_emails.txt")

FORM_LINK = os.getenv("GOOGLE_FORM_LINK")
SENDER_NAME = os.getenv("SENDER_NAME")
OUR_COMPANY = os.getenv("OUR_COMPANY")


def clean_value(value: object, fallback: str = "") -> str:
    if pd.isna(value):
        return fallback
    return str(value).strip()


def build_personalization_line(row: pd.Series) -> str:
    notes = clean_value(row.get("personalization_notes"))

    if notes:
        return notes

    city = clean_value(row.get("city"), "your market")
    service_type = clean_value(row.get("service_type"), "home service")

    return f"I noticed you're operating in the {city} market as a residential {service_type} company."


def generate_emails() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "first_name",
        "company_name",
        "service_type",
        "city",
        "state",
    ]

    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns in leads.csv: {missing_columns}")

    initial_emails = []
    follow_up_emails = []

    for _, row in df.iterrows():
        first_name = clean_value(row.get("first_name"), "there")
        company_name = clean_value(row.get("company_name"), "your company")
        service_type = clean_value(row.get("service_type"), "home service")
        city = clean_value(row.get("city"), "your market")
        state = clean_value(row.get("state"), "")
        personalization_line = build_personalization_line(row)

        template_data = {
            "first_name": first_name,
            "company_name": company_name,
            "service_type": service_type,
            "city": city,
            "state": state,
            "personalization_line": personalization_line,
            "form_link": FORM_LINK,
            "sender_name": SENDER_NAME,
            "our_company": OUR_COMPANY,
        }

        initial_email = INITIAL_EMAIL_TEMPLATE.format(**template_data)
        follow_up_email = FOLLOW_UP_EMAIL_TEMPLATE.format(**template_data)

        initial_emails.append(initial_email)
        follow_up_emails.append(follow_up_email)

    df["initial_email"] = initial_emails
    df["follow_up_email"] = follow_up_emails

    OUTPUT_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_CSV_PATH, index=False)

    with open(OUTPUT_TXT_PATH, "w", encoding="utf-8") as file:
        for index, row in df.iterrows():
            file.write("=" * 80 + "\n")
            file.write(f"LEAD {index + 1}: {row['company_name']}\n")
            file.write("=" * 80 + "\n\n")
            file.write(row["initial_email"])
            file.write("\n\n")
            file.write("-" * 80 + "\n\n")
            file.write(row["follow_up_email"])
            file.write("\n\n")

    return df