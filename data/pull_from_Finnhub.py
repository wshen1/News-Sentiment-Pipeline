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


class Pull_From_Finnhub:
    def __init__(self, base_dir, api_key, raw_output_dir, today_date):
        self.base_dir = base_dir
        self.api_key = api_key
        self.raw_output_dir = raw_output_dir
        self.today_date = today_date
        self.all_news = self.pull_data_from_Finnhub()
        self.news_collected_finnhub = self.agg_dat_from_Finnhub() 
        
        self.news_collected_finnhub['API'] = 'Finnhub'
        self.news_collected_finnhub['content'] = news_collected_finnhub["summary"].astype(str) + " " + news_collected_finnhub["news_content"].astype(str)
        

    def pull_data_from_Finnhub(self):
        params_lst = [
            {"category": "general", "token": self.api_key},
            {"category": "forex", "token": self.api_key},
            {"category": "crypto", "token": self.api_key},
            {"category": "merger", "token": self.api_key}
        ]
        all_news = []
        min_id = 0  # start from newest
        
        try:
            while True:
                # fetch a page
                for params in params_lst:
                    r = requests.get(self.base_dir , params={**params, "minId": min_id})
                    batch = r.json()
                    if not batch:
                        break
                
                    all_news.extend(batch)
                
                    # get the last id from this batch and use it to page further
                    last_id = batch[-1]["id"]
                    if last_id == min_id:
                        break
                    min_id = last_id
                
                    # be nice to the free rate limit
                    time.sleep(1)
        except:
            print(batch)
        return all_news

    def agg_dat_from_Finnhub(self):
        headline_lst = []
        summary_lst = []
        url_lst = []
        news_content_lst = [] 
        source_lst = []
    
        for pulle_new_finnhub in self.all_news:
            try:
                headline = pulle_new_finnhub['headline']
                summary = pulle_new_finnhub['summary']
                url = pulle_new_finnhub['url']
                news_content = pull_from_link(url)
                source = pulle_new_finnhub['source']
            
                headline_lst.append(headline)
                summary_lst.append(summary)
                news_content_lst.append(news_content)
                source_lst.append(source)
                url_lst.append(url)
            except:
                print('Error message due to: ', pulle_new_finnhub)
                
        
        df_Finnhub = pd.DataFrame(
            {
            "Headline": headline_lst,
            "summary": summary_lst,
            "news_content": news_content_lst,    
            "URL": url_lst,
            'source': source_lst
        })

        df_Finnhub['content'] = df_Finnhub["Headline"].astype(str) + " " + df_Finnhub["content"].astype(str)

        return df_Finnhub

    def export_Finnhub(self):
        print('Pulled news number from Finnhub API: ' , str(self.news_collected_finnhub.shape[0]) )
        print('saved at: ', f'{self.raw_output_dir}/Finnhub_{self.today_date}.csv')
        self.news_collected_finnhub[['Headline', 'content','URL', 'source']].to_csv(f'{self.raw_output_dir}/Finnhub_{self.today_date}.csv', index = False)


if __name__ == "__main__":
    with open("configs/config.yml", "r") as f:
        config = yaml.safe_load(f)
        api_finnhub_key_personal = config['inputs']['Finnhub_API']
        raw_output_dir = config['outputs']['pulled_daily_news_output_path']
        today_date = date.today()
        today_date = print(str(today_date).replace('-','')) 
        BASE = config['inputs']['Finnhub_Base']

        Finnhub_data = Pull_From_Finnhub(BASE, api_finnhub_key_personal, raw_output_dir, today_date  )
        Finnhub_data.export_Finnhub()
