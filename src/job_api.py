import os
from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")
apify_client = ApifyClient(APIFY_API_TOKEN)


def fetch_linkedin_jobs(search_query, location="India", rows=50):
    """Fetch jobs from LinkedIn via Apify (India only)."""
    run_input = {
        "keywords": search_query,
        "maxJobs": rows,
        "freshness": "all",
        "sortBy": "relevance",

        # India-only search
        "location": location,

        # DO NOT include experienceLevel → your actor restricts it
        # DO NOT use Residential proxy → no access
        "proxy": {
            "useApifyProxy": True
        },
    }

    run = apify_client.actor("BHzefUZlZRKWxkTck").call(run_input=run_input)
    jobs = list(apify_client.dataset(run["defaultDatasetId"]).iterate_items())
    return jobs


def fetch_naukri_jobs(search_query, location="India", rows=50):
    """Fetch jobs from Naukri via Apify (India only)."""
    run_input = {
        "keywords": search_query,
        "maxJobs": rows,
        "freshness": "all",
        "sortBy": "relevance",

        # India-only search
        "location": location,

        # Proxy – keep default only
        "proxy": {
            "useApifyProxy": True
        },
    }

    run = apify_client.actor("wsrn5gy5C4EDeYCcD").call(run_input=run_input)
    jobs = list(apify_client.dataset(run["defaultDatasetId"]).iterate_items())
    return jobs
