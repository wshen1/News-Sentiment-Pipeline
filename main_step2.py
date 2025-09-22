from models.utils import *
import time
import yaml
import torch
import pandas as pd
import numpy as np
import os
import torch
import nltk
import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix
from sklearn.metrics import classification_report
from nltk.stem import PorterStemmer
from wordcloud import WordCloud, STOPWORDS, ImageColorGenerator

from sklearn.preprocessing import LabelEncoder
from sklearn.impute import KNNImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_score

import warnings
warnings.filterwarnings('ignore')

import matplotlib.pyplot as plt
nltk.download('stopwords')
nltk.download('wordnet')
from sklearn.linear_model import LogisticRegression

### BERT
from transformers import BertTokenizer, BertModel, BertForSequenceClassification
# Load BERT tokenizer and model
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
model = BertModel.from_pretrained('bert-base-uncased')

from sklearn.feature_extraction.text import TfidfVectorizer
import datasets
from datasets import Dataset, DatasetDict
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification, DataCollatorWithPadding
from torch.utils.data import DataLoader
import itertools
from transformers import pipeline
import spacy
from spacy import displacy
from spacy.tokens import DocBin
from spacy import displacy
from spacy.training.example import Example
import random
import datetime
import scipy.stats as stats
import pandas_market_calendars as mcal
from datetime import datetime, date

import spacy
from spacy import displacy
from spacy.tokens import DocBin
from spacy import displacy
from spacy.training.example import Example
import random
import warnings



if __name__ == "__main__":
    with open("configs/config.yml", "r") as f:
        config = yaml.safe_load(f)
    raw_output_dir = config['outputs']['pulled_daily_news_output_path']
    step2_output_dir = config['outputs']['sentimental_output_path']
    os.makedirs(step2_output_dir, exist_ok=True)

    today_date = date.today()
    today_date = str(today_date).replace('-','')
    print(f"""Today's date is: """, today_date)

    # Active GPU
    if torch.cuda.is_available():        
        # Tell PyTorch to use the GPU.    
        device = torch.device("cuda")
        print('There are %d GPU(s) available.' % torch.cuda.device_count())
        print('We will use the GPU:', torch.cuda.get_device_name(0))
    else:
        print('No GPU available, using the CPU instead.')
        device = torch.device("cpu")

    ### Clean Data
    finnhub_pulled_data = pd.read_csv(f'''{raw_output_dir}/Finnhub_{today_date}.csv''')
    pubweb_pulled_data = pd.read_csv(f'''{raw_output_dir}/Public_Web_News_{today_date}.csv''')
    input_data = pd.concat([finnhub_pulled_data, pubweb_pulled_data]).reset_index(drop = True)
    input_data['cleaned_content'] = input_data['content'].apply(clean_text_data )

    ### Load Models
    model_path = 'models/Fine-Tuned-Content-5Class_Overfit0_Time_Series'
    tokenizer = BertTokenizer.from_pretrained(model_path)
    model = BertForSequenceClassification.from_pretrained(model_path)
    
    # Set the model to evaluation mode
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    model.eval()

    ### Make Sentimental Prediction
    start_time = time.time()
    predicted_summary = []
    batch_size = 100
    for i in range(0, input_data['cleaned_content'].shape[0], batch_size):
        
    
        text = input_data['cleaned_content'][i:i+batch_size].tolist() 
    
        inputs = tokenizer( text , return_tensors="pt", truncation=True, padding=True)
        inputs = {key: value.to(device) for key, value in inputs.items()}
    
        with torch.no_grad():
            outputs = model(**inputs)
            logits = outputs.logits
        predicted_classes = torch.argmax(logits, dim=1)
    
        predicted_summary.append(predicted_classes.tolist())
    
    predicted_summary = list(itertools.chain(*predicted_summary))
    input_data['Predict_Score_Content'] = predicted_summary
    
    ### Combine class 0 and 1 as negative, set 
    input_data['Final_Sentiment_Class'] = input_data['Predict_Score_Content'].apply(reclass_sentiment_group)
    input_data.to_csv(f'{step2_output_dir}/step2_{today_date}_Pulled_News_Labeled.csv',index= False)
    positive_news = input_data[input_data['Final_Sentiment_Class'] == 'Positive'].reset_index(drop = True)
    negative_news = input_data[input_data['Final_Sentiment_Class'] == 'Negative'].reset_index(drop = True)

    if positive_news.shape[0]>0:
        print('Example of Positive News: ')
        print(positive_news['content'][0])
    if negative_news.shape[0]>0:
        print('Example of Negative News: ')
        print(negative_news['content'][0])

    print(f'Saved the sentimental classification result at the path: ', f'{step2_output_dir}/step2_{today_date}_Pulled_News_Labeled.csv' )
    print("--- %s seconds to make sentimental classification prediction ---" % (time.time() - start_time))
    

##############################################################################################
    start_time = time.time()
    step3_input_data =pd.concat([positive_news,negative_news ]).reset_index(drop = True)
    nlp = spacy.load("models/custom_ner_model")

    ent_company_lst = []
    ent_seg_lst = []
    for input_text in step3_input_data['cleaned_content']:
        doc = nlp(input_text)
        
       #  Display the predictions
       # print("Named Entities, Phrases, and Concepts:")
    
        ent_seg = []
        ent_company = []
        for ent in doc.ents:
            #print(f"{ent.text} ({ent.label_})")
            if ent.label_ == 'COMPANY':
                ent_company.append(ent.text)
            else:
                ent_seg.append(ent.text)
        
        ent_company_lst.append(ent_company)
        ent_seg_lst.append(ent_seg)
    
    step3_input_data['company'] = ent_company_lst
    step3_input_data['segment'] = ent_seg_lst

    step3_input_data.to_csv(f'{step2_output_dir}/step3_{today_date}_Labeled_Company_Segment.csv',index= False)
    print("--- %s seconds to Label the company names and sectors ---" % (time.time() - start_time))

    neg_company = [" ".join(map(str, sublist)) for sublist in step3_input_data[step3_input_data['Final_Sentiment_Class'] =='Negative']['company']]
    pos_company = [" ".join(map(str, sublist)) for sublist in step3_input_data[step3_input_data['Final_Sentiment_Class'] =='Positive']['company']]
    
    print('Negative Information: ')
    print(set(neg_company))
    
    print('Positive Information: ')
    print(set(pos_company))

    

    


    
