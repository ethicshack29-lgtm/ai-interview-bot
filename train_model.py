import pandas as pd
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
import nltk
from nltk.corpus import stopwords
import re

# Ensure nltk data is downloaded
nltk.download('stopwords')
stop_words = set(stopwords.words('english'))

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    text = ' '.join([w for w in text.split() if w not in stop_words])
    return text

def train_and_save_model():
    print("Loading dataset...")
    try:
        df = pd.read_csv('data/dataset.csv')
    except FileNotFoundError:
        print("Error: data/dataset.csv not found.")
        return

    print("Preprocessing data...")
    df['cleaned_answer'] = df['answer'].apply(clean_text)

    X = df['cleaned_answer']
    y = df['score']

    print("Training model...")
    # Create a pipeline with TF-IDF and Logistic Regression
    model = make_pipeline(TfidfVectorizer(), LogisticRegression())
    model.fit(X, y)

    print("Saving model and vectorizer...")
    if not os.path.exists('model'):
        os.makedirs('model')
    
    with open('model/interview_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("Model saved to model/interview_model.pkl")

if __name__ == "__main__":
    train_and_save_model()
