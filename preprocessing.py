import nltk
from nltk.corpus import stopwords
import joblib
import tensorflow as tf
import re

# Check if the stopwords are already downloaded
try:
    stop_words = set(stopwords.words('english'))
    stop_words.remove('not')
except LookupError:
    nltk.download('stopwords')



# Load the tokenizer (make sure to adjust the path if necessary)
tokenizer = joblib.load('tokenizer.pkl')
model = joblib.load('sentiment_lstm_model.pkl')

def preprocess(text):
    review=re.sub('@\S+|https?:\S+|http?:\S|[^A-Za-z0-9]+',' ',text)
    review=review.lower()
    review=review.split()
    review=[word for word in review if not word in stop_words]
    print(review)
    review=tf.keras.preprocessing.sequence.pad_sequences(tokenizer.texts_to_sequences([review]), maxlen=300)
    return review

def prediction(review):
    review=preprocess(review)
    score=model.predict(review)
    score=score[0]
    
    if score<0.4:
        mood = "Negative"
    elif score>0.4 and score<0.6:
        mood  = "Neutral"
    else:
        mood = "Positive"
    
    return mood