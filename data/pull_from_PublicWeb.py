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


class pull_data_PublicWeb:
    def __init__(self, max_page, public_url_lst, raw_output_dir, today_date ):
        self.max_page = max_page
        self.public_url_lst = public_url_lst
        self.public_web_pulled_link =  self.pull_title_link()
        self.pub_news_data = self.get_content_from_public_link()
        self.raw_output_dir = raw_output_dir
        self.today_date = today_date

    def pull_title_link(self):
        headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/117.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": "https://www.google.com/",
        "Connection": "keep-alive",
        }
    
        collect_dictionary ={}
        
        for base_url in self.public_url_lst:
            print(base_url)
            all_headlines = []
            all_link = []
            all_publish_time = []
            
            for page in range(1, self.max_page):
                url = f"{base_url}?page={page}"
                r = requests.get(url, headers=headers, timeout=15)
                if r.status_code != 200:
                    print(f"Failed on page {page}, status {r.status_code}")
                    break
                
                soup = BeautifulSoup(r.text, "html.parser")
                headlines = []
                links = []
                
                for h in soup.find_all("h3"):
                    a = h.find("a")   
                    if a and "href" in a.attrs:
                        title = a.get_text(strip=True)
                        link = a["href"]
                        headlines.append(title)
                        links.append(link)
                time_lst = [i['datetime'] for i in  soup.find_all("time") ]
                all_headlines.extend(headlines)
                all_link.extend(links)
                all_publish_time.append(time_lst)
                
                time.sleep(1)  # be polite to server
        
            collect_dictionary[base_url] = {}
            collect_dictionary[base_url]['Title'] = all_headlines
            collect_dictionary[base_url]['Link'] = all_link
            collect_dictionary[base_url]['Publish_Time'] = all_publish_time
            
        return collect_dictionary
        
    def get_content_from_public_link(self):
        public_pulled_content = []
        for key, value in self.public_web_pulled_link.items():
            source = key
            titles = value['Title']
            links = value['Link']
            pub_times = value['Publish_Time']
            content_lst = []
            for link in links:
                try:
                    content = pull_from_link(link)
                    content_lst.append(content)
                except:
                    content_lst.append('')
            
            df_summary = pd.DataFrame(
            {
            "Headline": titles,
            "content": content_lst,
             "URL": links
            })
            df_summary['source'] = key
        public_pulled_content.append(df_summary)
        agg_result = pd.concat(public_pulled_content).dropna().reset_index(drop = True)
        agg_result['content'] = agg_result["Headline"].astype(str) + " " + agg_result["content"].astype(str)
        agg_result = agg_result[['Headline', 'content','URL', 'source']]
        
        return agg_result
    
    def export_pulled_data(self):
        print('Pulled news number from public website: ' , str(self.pub_news_data.shape[0]) )
        print('saved at: ', f'''{self.raw_output_dir}/Public_Web_News_{self.today_date}.csv''')
        self.pub_news_data.to_csv(f'{self.raw_output_dir}/Public_Web_News_{self.today_date}.csv', index = False)  


if __name__ == "__main__":
    with open("configs/config.yml", "r") as f:
        config = yaml.safe_load(f)
    api_finnhub_key_personal = config['inputs']['Finnhub_API']
    raw_output_dir = config['outputs']['pulled_daily_news_output_path']
    max_page_pubwebsite = config['inputs']['max_page_pubwebsite']
    today_date = date.today()
    today_date = print(str(today_date).replace('-','')) 
    
    public_pulled_web = pull_data_PublicWeb(max_page_pubwebsite, public_url_web_lst, raw_output_dir, today_date )
    public_pulled_web.export_pulled_data()