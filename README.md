# AI Content Planner

A Django app that plans a month of social media content for a small business with an LLM, then turns each idea into a ready-to-edit design in Canva.

## What it does

- **Content strategy:** each company has goals, content pillars and platforms. The app uses them to build a content calendar (it also knows local holidays).
- **Post ideas and copy:** GPT writes the post idea, the guidance for the design and the caption. "More ideas" asks for alternatives.
- **Images:** pulls matching stock photos from Pexels.
- **Canva integration:** OAuth with Canva Connect, lists brand templates, creates a design from a template and exports it.

## How it is organized

| Module | Role |
|---|---|
| `services/intelligence_service` | LLM sources behind a common interface (swap models without touching callers) |
| `services/copy_service` | Caption and copy generation |
| `services/image_service` | Stock image search |
| `services/post_service`, `services/generation_service` | Post templates and calendar generation |
| `canva` | Canva Connect OAuth and design API |
| `companies`, `content`, `social` | Company profile, goals, pillars and platforms |
| `generator` | Calendar and post-creation screens |

## Stack

Python, Django, Django REST Framework, aiohttp (async calls to the LLM), OpenAI API, Pexels API, Canva Connect API, pytest.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add your own keys
python manage.py migrate
python manage.py runserver
```

`scripts/populate_company.py` seeds a fictional company with a content strategy, so you can try the flow end to end.
