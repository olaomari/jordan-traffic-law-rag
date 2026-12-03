import sys
sys.path.insert(0, "src")
from vector_search import BgeM3Embedder, search

questions = [
    "شو يعني مركبة؟",
    "إذا سقت سيارة بدون رخصة شو العقوبة؟",
    "هل لازم يكون عندي تأمين حتى أرخص السيارة؟",
]

e = BgeM3Embedder()
for q in questions:
    results = search(q, top_k=3, embedder=e)
    print("\nQuestion:", q)
    for r in results:
        print(f"  Article {r.article_number}: {r.text[:120]}")