STEPS = ["email", "verify_email", "password", "profile", "company", "role", "team_size",
         "goals", "integrations", "billing", "tour", "invite"]
REQUIRED = ["email", "verify_email", "password"]

def required_steps():
    return list(REQUIRED)
