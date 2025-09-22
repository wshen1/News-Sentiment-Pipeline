Model Predction Pipeline:

1. main_step1.py
   Pull daily news data from Finnhub and public sources.  
2. main_step2.py
   * Clean the pulled data
   * Pass to the trained model
   * Get the result about the sentiments of news
   * Use the NER models to extract the company names and sectors from the cleaned content.

Analysis Code:
   * PipeLine_FinHub_V1.ipynb
     Analysis to evaluate the relationship with stock hold duration and return
   * Step2-Scoring(Modelling).ipynb
     Code to train the sentimental classification model.
   * Step2_1_Sentiment_Classification.ipynb
     Example to predict with the sentimental classification model.
   * Step2_2_NER.ipynb
     Code to train the NER model and make the prediction.

folders:
   * configs: (removed)
   * data: packages to pull daily news data
   * models: trained model (removed)
