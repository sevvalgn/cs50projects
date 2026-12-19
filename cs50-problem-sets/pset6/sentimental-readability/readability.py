import string

text = input("Text: ")
sentenceCount = 0.0
punctuation = 0
spaceCount = 0
for n in text:
    if n == "." or n == "?" or n == "!" or n == "...":
        sentenceCount += 1
        # added string import for punctuation
    if n in string.punctuation:
        punctuation += 1
    elif n.isspace():
        spaceCount += 1

letter = float(len(text) - spaceCount - punctuation)
wordCount = float(spaceCount + 1)

L = float(letter * 100 / wordCount)
S = float(sentenceCount * 100 / wordCount)

grade = 0.0588 * L - 0.296 * S - 15.8

x = round(grade)
if x < 2:
    print("Before Grade 1")
elif x > 15:
    print("Grade 16+")
else:
    print(f"Grade {x}")
