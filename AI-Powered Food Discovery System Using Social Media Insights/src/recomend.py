import pandas as pd
import torch
import numpy as np
import faiss
from transformers import DistilBertTokenizer, DistilBertModel
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"


# Load dataset and FAISS index
df = pd.read_csv("processed_data.csv")
index = faiss.read_index("faiss_index.bin")

# Load DistilBERT
device = "cpu"
tokenizer = DistilBertTokenizer.from_pretrained("distilbert-base-uncased")
model = DistilBertModel.from_pretrained("distilbert-base-uncased").to(device)

def recommend(query, top_k=7):
    # Encode query with DistilBERT
    query_embedding = tokenizer(query, padding=True, truncation=True, return_tensors="pt")

    with torch.no_grad():
        query_vector = model(**query_embedding).last_hidden_state[:, 0, :].numpy()

    # Convert query embedding to float32
    query_vector = np.asarray(query_vector, dtype=np.float32)

    # Add dummy numerical features (Mean or Zero)
    dummy_numeric_features = np.zeros((1, 2), dtype=np.float32)  # [Price, Rating] → 2 dims

    # Concatenate text embeddings (768) with dummy numeric features (2) → Total: 770
    query_vector = np.hstack((query_vector, dummy_numeric_features))

    print(f"FAISS index dimension: {index.d}")
    print(f"Query vector dimension: {query_vector.shape[1]}")

    # Search in FAISS
    distances, indices = index.search(query_vector, top_k)

    results = df.iloc[indices[0]].copy()
    results["Distance"] = distances[0]

    # Print results
    for i, row in results.iterrows():
        print(f"🔹 {row['Name of Restaurant']} ({row['Location']})")
        print(f"   - Cuisine: {row['Cuisine']}")
        print(f"   - Best Dish: {row['Top Dishes']}")
        print(f"   - Price for Two: ₹{row['Price for 2']} | Rating: {row['Dining Rating']}/5")
        print(f"   - Reason: Matches your query based on cuisine, rating, and price.\n")


# Test recommendation
recommend("")
