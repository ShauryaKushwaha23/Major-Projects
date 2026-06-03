with open('demo1.txt', 'r', encoding='utf-8') as f1, \
     open('demo2.txt', 'r', encoding='utf-8') as f2:

    text1 = f1.read().lower()
    text2 = f2.read().lower()

words1 = set(text1.split())
words2 = set(text2.split())

common = words1.intersection(words2)
total = words1.union(words2)

similarity = len(common) / len(total)

print(f"Similarity: {similarity:.2%}")