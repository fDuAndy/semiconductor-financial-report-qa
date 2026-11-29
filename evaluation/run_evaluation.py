import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUESTIONS = ROOT / "questions.json"
ASSESSMENT = ROOT / "assessment.json"
sys.path.insert(0, str(ROOT.parent))
from app import BM25_B, BM25_K1, RRF_K, retrieve, search_response


def main():
    run_name = sys.argv[1] if len(sys.argv) > 1 else "teacher_feedback_fused"
    question_rows = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    assessment_rows = json.loads(ASSESSMENT.read_text(encoding="utf-8")).get("results", [])
    assessment_by_id = {item["id"]: item for item in assessment_rows}
    results = []
    status_counts = {"pass": 0, "partial": 0, "fail": 0, "unrated": 0}

    for question in question_rows:
        retrieved = retrieve(question["question"], limit=10)
        response = search_response(question["question"])
        human = assessment_by_id.get(question["id"])
        status = human.get("status", "unrated") if human else "unrated"
        status_counts[status] = status_counts.get(status, 0) + 1
        results.append({
            **question,
            "retrieval": {
                "items": retrieved,
                "coverage": response["coverage"],
                "source_citations": [
                    {
                        "passage_id": hit["id"],
                        "company": hit["company"],
                        "code": hit["code"],
                        "report_year": hit["report_year"],
                        "source_file": hit["source_file"],
                        "pdf_page": hit["pdf_page"],
                        "source_url": hit["source_url"],
                    }
                    for hit in retrieved
                ],
            },
            "response": {"answer": response["answer"]},
            "answer_evaluation": ({
                "status": human["status"],
                "reference_answer": human["answer"],
                "cited_passage_ids": human.get("citations", []),
                "error_analysis": human.get("error", ""),
                "rubric": question["rubric"],
                "evaluation_type": "human-reviewed development question",
            } if human else {
                "status": "unrated",
                "reference_answer": None,
                "cited_passage_ids": [],
                "error_analysis": "No human assessment entry was found.",
                "rubric": question["rubric"],
                "evaluation_type": "pending",
            }),
        })

    output = ROOT / f"{run_name}.json"
    payload = {
        "run": run_name,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "questions_file": "questions.json",
        "assessment_file": "assessment.json",
        "retrieval_method": {
            "keyword": "BM25",
            "bm25_k1": BM25_K1,
            "bm25_b": BM25_B,
            "vector": "TF-IDF sparse-vector cosine",
            "fusion": "Reciprocal Rank Fusion (RRF)",
            "rrf_k": RRF_K,
            "top_k": 10,
        },
        "question_count": len(results),
        "answer_evaluation_summary": status_counts,
        "results": results,
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(results)} fused retrieval and answer-evaluation records to {output}")


if __name__ == "__main__":
    main()
