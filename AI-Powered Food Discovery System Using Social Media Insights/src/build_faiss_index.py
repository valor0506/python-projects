import faiss
import numpy as np

# Load saved embeddings
embeddings_np = np.load("embeddings.npy")

# Create FAISS index
d = embeddings_np.shape[1]  # Embedding dimension
index = faiss.IndexFlatL2(d)
index.add(embeddings_np)

# Save index to disk
faiss.write_index(index, "faiss_index.bin")

print("✅ FAISS index built and saved!")