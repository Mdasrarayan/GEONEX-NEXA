
from pathlib import Path
import re

KB_DIR=Path(__file__).resolve().parent.parent/"knowledge_base"
STOP={"what","is","your","the","a","an","i","my","me","can","you","please","how","do","does","where","when","to","for","of","and","or","it","this","that","our","in","on","with","want","need","tell"}

def _tokens(text):
    words=re.findall(r"[a-z0-9]+",text.lower())
    normalized=set()
    for word in words:
        if word in STOP or len(word)<3:
            continue
        if word.endswith("ies") and len(word)>4: word=word[:-3]+"y"
        elif word.endswith("s") and len(word)>4: word=word[:-1]
        normalized.add(word)
    return normalized

def retrieve_answer(query):
    docs=[]
    for path in KB_DIR.glob("*.txt"):
        text=path.read_text(encoding="utf-8")
        docs.append((path.stem,text))
    q=_tokens(query)
    best=None
    best_score=0
    for name,text in docs:
        topic=text.split("Answer:",1)[0]
        topic_tokens=_tokens(topic)
        body_tokens=_tokens(text)
        score=3*len(q & topic_tokens)+len(q & body_tokens)
        if score>best_score:
            best=(name,text)
            best_score=score
    if not best or best_score<3:
        return None,None
    name,text=best
    answer=text.split("Answer:",1)[-1].strip() if "Answer:" in text else text
    return answer,name.replace("_"," ").title()
