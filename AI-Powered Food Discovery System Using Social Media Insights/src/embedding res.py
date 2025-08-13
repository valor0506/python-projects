import pandas as pd
import torch
import numpy as np
from transformers import DistilBertTokenizer, DistilBertModel

# Load dataset
df = pd.read_csv("Zomato Chennai Listing 2020.csv") 

# Combine text fields for context
df["combined_text"] = df["Name of Restaurant"] + " " + df["Location"] + " " + df["Cuisine"] + " " + df["Top Dishes"]

# Load DistilBERT (on CPU)
device = "cpu"
tokenizer = DistilBertTokenizer.from_pretrained("distilbert-base-uncased")
model = DistilBertModel.from_pretrained("distilbert-base-uncased").to(device)

# Tokenize text
tokens = tokenizer(df["combined_text"].tolist(), padding=True, truncation=True, return_tensors="pt")

# Generate embeddings
with torch.no_grad():
    embeddings = model(**tokens).last_hidden_state[:, 0, :]  # CLS token representation

# Convert numerical features
numeric_features = torch.tensor(df[["Price for 2", "Dining Rating"]].values, dtype=torch.float32)

# Concatenate embeddings + numerical features
full_embeddings = torch.cat((embeddings, numeric_features), dim=1)

# Save embeddings and dataset
np.save("embeddings.npy", full_embeddings.numpy())  # Save embeddings
df.to_csv("processed_data.csv", index=False)  # Save processed dataset

print("✅ Embeddings generated and saved!")
