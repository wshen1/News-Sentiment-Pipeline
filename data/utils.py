import requests
from bs4 import BeautifulSoup
import pandas as pd
import yaml
import os
import requests, time
from datetime import date
import pandas as pd
import urllib.request


def pull_from_link(url_link):
    # Step 1. Send request
    headers = {"User-Agent": "Mozilla/5.0"}   # helps avoid blocking
    response = requests.get(url_link, headers=headers)
    
    # Step 2. Parse HTML
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Step 3. Find article content
    # Many finance sites wrap text in <p> tags inside <article> or content div
    paragraphs = soup.find_all("p")
    
    # Step 4. Join all text
    article_text = "\n".join([p.get_text() for p in paragraphs])
    return article_text
