import json, time
from pathlib import Path
from app.rag_pipeline import answer_question
from app.retrieval import retrieve

ROOT = Path(__file__).resolve().parents[1]
EVAL_PATH = ROOT / "evaluation" / "evaluation_questions.json"
REPORT_DIR = ROOT / "reports"

def retrieval_metrics(cases, mode):
    hit1 = hit3 = mrr = 0.0
    for case in cases:
        if not case["answerable"]:
            continue
        docs = retrieve(case["question"], mode=mode, k=3, role="employee")
        found = [d.metadata.get("source") for d in docs]
        relevant = set(case.get("supporting_sources", []))
        ranks = [i for i, src in enumerate(found, 1) if src in relevant]
        if ranks:
            hit3 += 1
            if ranks[0] == 1: hit1 += 1
            mrr += 1.0 / ranks[0]
    n = max(1, sum(1 for c in cases if c["answerable"]))
    return {"hit_at_1": hit1/n, "hit_at_3": hit3/n, "mrr_at_3": mrr/n}

def main():
    cases = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    results = {"retrieval": {}, "answer_accuracy": None, "abstention_accuracy": None,
               "citation_validity": None, "average_latency_ms": None}
    for mode in ["dense", "keyword", "hybrid"]:
        results["retrieval"][mode] = retrieval_metrics(cases, mode)
    answer_ok = abstain_ok = citation_ok = 0
    latencies = []
    for c in cases:
        start = time.perf_counter()
        try:
            result = answer_question(c["question"], mode="hybrid", role="employee")
            latencies.append((time.perf_counter()-start)*1000)
            text = result["answer"].lower()
            if c["answerable"]:
                keywords = [x.lower() for x in c.get("expected_keywords", [])]
                answer_ok += bool(keywords) and any(k in text for k in keywords)
            else:
                abstain_ok += "don't have enough information" in text
            valid_labels = {x["label"] for x in result.get("retrieved_sources", [])}
            cited_labels = {x["label"] for x in result.get("citations", [])}
            citation_ok += cited_labels.issubset(valid_labels)
        except Exception as exc:
            print("Evaluation case failed:", c["id"], exc)
    answerable = max(1, sum(c["answerable"] for c in cases))
    unanswerable = max(1, sum(not c["answerable"] for c in cases))
    results["answer_accuracy"] = answer_ok / answerable
    results["abstention_accuracy"] = abstain_ok / unanswerable
    results["citation_validity"] = citation_ok / max(1, len(cases))
    results["average_latency_ms"] = sum(latencies)/max(1, len(latencies))
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR/"metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
