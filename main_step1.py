import requests
from bs4 import BeautifulSoup
import pandas as pd
import yaml
import os
import requests, time
from datetime import date
import pandas as pd
import urllib.request
import time
from data.utils import *
from data.pull_from_Finnhub import *
from data.pull_from_PublicWeb import *


if __name__ == "__main__":
    with open("configs/config.yml", "r") as f:
        config = yaml.safe_load(f)
        
    api_finnhub_key_personal = config['inputs']['Finnhub_API']
    max_page_pubnews = config['inputs']['max_page_pubwebsite']
    base_dir_finnhub = config['inputs']['Finnhub_Base']

    raw_output_dir = config['outputs']['pulled_daily_news_output_path']
    os.makedirs(raw_output_dir, exist_ok=True)
    
    today_date = date.today()
    today_date = str(today_date).replace('-','')

    ### Pull News from FINNHUB API
    finnhub_news = Pull_From_Finnhub( base_dir_finnhub, api_finnhub_key_personal, raw_output_dir, today_date)
    finnhub_news.export_Finnhub()

    ### Pull News from public website
    public_pulled_web = pull_data_PublicWeb(max_page, public_url_web_lst, raw_output_dir, today_date )
    public_pulled_web.export_pulled_data()



    
