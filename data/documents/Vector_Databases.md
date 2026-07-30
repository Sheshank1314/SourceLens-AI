# Vector Databases and Semantic Search

Vector databases are specialized storage systems designed to handle high-dimensional vectors, which are mathematical representations of data such as text, images, or audio. They are a critical component of modern AI applications, particularly Retrieval-Augmented Generation (RAG).

## Semantic Search

Traditional search engines rely on keyword matching. If a user searches for "automobile," a keyword engine might completely miss a document that only uses the word "car."

Semantic search solves this by converting words into dense vectors using an embedding model. Because "automobile" and "car" have similar meanings, their vectors will be located close to each other in vector space. 

## Distance Metrics

To find the most relevant documents, a vector database calculates the distance between the query vector and the document vectors. Common metrics include:
- **Cosine Similarity**: Measures the angle between two vectors. Highly used in NLP.
- **Euclidean Distance (L2)**: Measures the straight-line distance between two points. FAISS often uses exact L2 search by default.
- **Dot Product**: Useful when vectors are normalized.

## FAISS (Facebook AI Similarity Search)

FAISS is an open-source library that allows developers to quickly search for embeddings that are similar to each other. It is heavily optimized for speed and can handle billions of vectors.
