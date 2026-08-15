# ResolveAI — AI Grievance System

A premium Streamlit interface for classifying public grievances and routing them to the appropriate department.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The app loads the included classifier, vectorizer, and label encoder, then predicts one of six departments: Banking, College, Electricity, Internet, Road, or Water.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository.
3. Set the entry point to `app.py` and deploy.

No secrets are required for the current version.

Previous Flask deployment: https://ai-grievance-flask.onrender.com
