def generate_post(name: str, role: str, industry: str, interests: str) -> str:
    return (
        f"Hello LinkedIn 👋\n\n"
        f"My name is {name}, and I work as a {role} in the {industry} industry. "
        f"I am passionate about {interests} and excited to share insights with my network!"
    )
