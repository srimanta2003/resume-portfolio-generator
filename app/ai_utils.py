import os

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')


def resume_summary(text: str) -> str:
    """Return a short resume summary. If OpenAI API key is configured, call the API; otherwise return a simple heuristic summary."""
    if not text:
        return ''
    if OPENAI_API_KEY:
        try:
            import openai
            openai.api_key = OPENAI_API_KEY
            prompt = f"Write a professional 2-sentence resume summary from the following profile info:\n{text}"
            resp = openai.Completion.create(engine='text-davinci-003', prompt=prompt, max_tokens=60)
            return resp.choices[0].text.strip()
        except Exception:
            pass
    # Fallback simple summary
    lines = text.strip().split('\n')
    first = lines[0] if lines else ''
    return f"{first} — motivated and quick learner with hands-on experience."[:250]


def skill_suggestions(skills_text: str) -> list:
    """Provide suggested related skills. Uses OpenAI if available, else a simple heuristic split."""
    if OPENAI_API_KEY:
        try:
            import openai
            openai.api_key = OPENAI_API_KEY
            prompt = f"Given these skills: {skills_text}. Suggest up to 6 additional related skills as a comma-separated list." 
            resp = openai.Completion.create(engine='text-davinci-003', prompt=prompt, max_tokens=50)
            text = resp.choices[0].text.strip()
            return [s.strip() for s in text.replace('\n',',').split(',') if s.strip()]
        except Exception:
            pass
    # fallback: simple split and return lowercase unique
    parts = [p.strip() for p in skills_text.split(',') if p.strip()]
    basics = ['Git', 'Docker', 'CI/CD', 'REST APIs', 'Testing']
    return list(dict.fromkeys(parts + basics))[:6]