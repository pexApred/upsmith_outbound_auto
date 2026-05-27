from scripts.generate_emails import generate_emails

if __name__ == "__main__":
    generated_df = generate_emails()
    print(f"Generated emails for {len(generated_df)} leads.")
    print("Saved output to output/personalized_leads.csv")
    print("Saved readable emails to output/generated_emails.txt")