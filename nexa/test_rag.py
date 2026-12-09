
from nexa.rag import NEXARAG

print("\nStarting NEXA RAG test...")

rag = NEXARAG()

print("\nLoading knowledge documents...")

count = rag.load_documents()

print(f"\nSuccessfully loaded {count} documents!")

print("\nTesting document search...")

question = "What should I do if my package arrives damaged?"

results = rag.search(question)

print("\nSearch results:")

for result in results:
    print("\nSource:", result["source"])
    print("Content:", result["content"])

print("\nNEXA RAG test completed!")
