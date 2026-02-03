import string

from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from typing import List, Tuple

def clean_text(text: str) -> str:

    text = text.translate(str.maketrans("", "", string.punctuation))
    
    tokens = word_tokenize(text)

    tokens = [t.lower() for t in tokens if t.isalpha()]
    
    exclude_words = {
        "overview", "key", "responsibility", "required", "qualification",
        "about", "role", "background", "tool", "technology"
    }

    stop_words = set(stopwords.words('english'))
    tokens = [t for t in tokens if t not in stop_words and t not in exclude_words]

    lemmatizer = WordNetLemmatizer()
    tokens = [lemmatizer.lemmatize(t) for t in tokens]

    return ' '.join(tokens)

def get_embeddings(model,  text: List[str]) -> Tuple[List, List]:
    clean_texts = [clean_text(t) for t in text]
    text_embeddings = model.encode(clean_texts)
    
    return text_embeddings