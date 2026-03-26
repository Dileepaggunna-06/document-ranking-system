import re

RST_RELATIONS = {
    "elaboration":   ["for example", "for instance", "in other words",
                      "specifically", "in fact", "that is", "such as"],

    "contrast":      ["however", "but", "on the other hand", "although",
                      "yet", "nevertheless", "in contrast", "whereas"],

    "cause":         ["because", "therefore", "thus", "as a result",
                      "consequently", "since", "so", "due to"],

    "background":    ["previously", "before", "historically",
                      "in the past", "earlier", "originally"],

    "summary":       ["in conclusion", "to summarize", "overall",
                      "in summary", "finally", "in short"],

    "condition":     ["if", "unless", "provided that", "in case",
                      "when", "whenever", "assuming that"],

    "justify":       ["importantly", "significantly", "notably",
                      "crucially", "especially", "above all"],
}


def extract_rst_features(text):
    text_lower = text.lower()
    sentences  = re.split(r'[.!?]+', text)
    sentences  = [s.strip() for s in sentences if len(s.strip()) > 10]
    words      = text_lower.split()

    features = {}

    features["num_sentences"] = len(sentences)

    if sentences:
        avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
        features["avg_sentence_length"] = round(avg_len, 2)
    else:
        features["avg_sentence_length"] = 0

    relation_counts = {}
    total_relations = 0

    for relation, markers in RST_RELATIONS.items():
        count = 0
        for marker in markers:
            count += text_lower.count(marker)
        relation_counts[relation] = count
        total_relations += count

    features["relation_counts"]  = relation_counts
    features["total_relations"]  = total_relations
    features["relation_variety"] = sum(1 for v in relation_counts.values() if v > 0)


    nucleus_count = sum(
        1 for s in sentences
        if 5 <= len(s.split()) <= 20
    )
    features["nucleus_count"] = nucleus_count


    satellite_count = sum(
        1 for s in sentences
        if len(s.split()) > 20
    )
    features["satellite_count"] = satellite_count

    unique_words = set(words)
    if len(words) > 0:
        cohesion = 1 - (len(unique_words) / len(words))
        features["lexical_cohesion"] = round(cohesion, 3)
    else:
        features["lexical_cohesion"] = 0

    return features


# ============================================================
#   STEP 2 : COHERENCE SCORER
# ============================================================

def score_document(features):
    """
    Scores a document using RST features.
    Max score = 100
    """
    score   = 0
    details = []

    # Score 1: Sentence count (up to 20 pts)
    s1 = min(features["num_sentences"] * 2, 20)
    score += s1
    details.append(f"  Sentences        : {features['num_sentences']}  → +{s1} pts")

    # Score 2: RST relations found (up to 30 pts)
    s2 = min(features["total_relations"] * 3, 30)
    score += s2
    details.append(f"  RST relations    : {features['total_relations']}  → +{s2} pts")

    # Score 3: Relation variety (up to 20 pts)
    s3 = features["relation_variety"] * 3
    score += s3
    details.append(f"  Relation types   : {features['relation_variety']}  → +{s3} pts")

    # Score 4: Nucleus/Satellite balance (up to 20 pts)
    n = features["nucleus_count"]
    s = features["satellite_count"]
    total = n + s
    if total > 0:
        balance = s / total
        if 0.3 <= balance <= 0.7:
            s4 = 20
        else:
            s4 = 8
    else:
        s4 = 0
    score += s4
    details.append(f"  N/S balance      : {n} nucleus / {s} satellite  → +{s4} pts")

    # Score 5: Lexical cohesion (up to 10 pts)
    s5 = int(features["lexical_cohesion"] * 10)
    score += s5
    details.append(f"  Lexical cohesion : {features['lexical_cohesion']}  → +{s5} pts")

    return min(score, 100), details




def rank_all_documents(documents):

    print("\n" + "=" * 60)
    print("   READABILITY-BASED DOCUMENT RANKING")
    print("   Using RST (Rhetorical Structure Theory)")
    print("=" * 60)

    results = []

    for name, text in documents:
        features = extract_rst_features(text)
        score, details = score_document(features)
        results.append((name, score, details, features))

    # Sort by score - highest first
    results.sort(key=lambda x: x[1], reverse=True)

    # Print results
    for rank, (name, score, details, features) in enumerate(results, start=1):

        # Determine readability label
        if score >= 75:
            label = "EXCELLENT"
        elif score >= 55:
            label = "GOOD"
        elif score >= 35:
            label = "AVERAGE"
        else:
            label = "LOW"

        print(f"\n  RANK #{rank}  ━━  {name}")
        print(f"  Score : {score}/100  [{label}]")
        print(f"  RST Relations found: {features['relation_counts']}")
        print(f"  Breakdown:")
        for d in details:
            print(d)
        print("  " + "─" * 50)

    print("\n" + "=" * 60)
    print(f"  BEST DOCUMENT  : {results[0][0]}  (Score: {results[0][1]})")
    print(f"  WORST DOCUMENT : {results[-1][0]}  (Score: {results[-1][1]})")
    print("=" * 60 + "\n")
documents = [

    ("Document 1 - Academic",
     """
     Rhetorical Structure Theory is a framework for analyzing discourse coherence.
     It was developed by Mann and Thompson in 1988. The theory proposes that texts
     are organized into hierarchical structures. For example, a nucleus carries the
     main idea, whereas a satellite provides supporting information. However, not all
     relations are equally important. Because coherence affects readability, it is
     crucial to evaluate discourse structure. In conclusion, RST provides a powerful
     tool for text analysis.
     """),

    ("Document 2 - Simple",
     """
     The dog ran fast. It was happy. The park was nice. Children played there.
     The weather was good. Everyone enjoyed it.
     """),

    ("Document 3 - News Article",
     """
     Scientists have discovered a new method for analyzing text coherence.
     Specifically, the method uses discourse relations to evaluate how well
     a document is structured. As a result, it can automatically rank documents
     by their readability. Previously, such analysis required manual effort.
     However, this new approach automates the process. Since coherence is
     important for communication, this tool can help writers improve their work.
     Importantly, the method works across multiple languages and domains.
     Therefore, it has wide applications in education and publishing.
     """),

    ("Document 4 - Your Own Document",
     """
     Replace this text with your own document.
     You can paste any paragraph here.
     The system will automatically score and rank it.
     """),

]

rank_all_documents(documents)