import argparse
import json
from pathlib import Path


from RAG.generator import generate
from RAG.prompt import build_messages
from RAG.retriever import retrieve


HERE = Path(__file__).resolve().parent
REFUSAL = "could not find"




def evaluate(with_answers: bool, k: int) -> None:
    tests = json.loads((HERE / "test_questions.json").read_text(encoding="utf-8"))
    results = []
    ranks = []
    refused = off_topic = 0


    for test in tests:
        question, expected = test["question"], test["expected_url"]
        chunks = retrieve(question, k)
        row = {"question": question, "expected_url": expected,
               "retrieved": [c["url"] for c in chunks]}


        if expected:
            rank = next((n for n, c in enumerate(chunks, 1) if expected in c["url"]), 0)
            ranks.append(rank)
            row["rank"] = rank
            print(f"{'HIT ' + str(rank) if rank else 'MISS ':6} {question}")


        if with_answers:
            row["answer"] = generate(build_messages(question, chunks))
            if not expected:
                off_topic += 1
                ok = REFUSAL in row["answer"].lower()
                refused += ok
                print(f"{'REFUSED' if ok else 'ANSWERED'} (off-topic) {question}")
            print(f"       {row['answer']}\n")
        results.append(row)


    print(f"\nHit@{k}: {sum(1 for r in ranks if r)}/{len(ranks)}")
    print(f"MRR: {sum(1 / r for r in ranks if r) / max(len(ranks), 1):.2f}")
    if with_answers:
        print(f"Off-topic refused: {refused}/{off_topic}")


    (HERE / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Details saved to evaluation/results.json")




if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", action="store_true", help="also generate answers")
    parser.add_argument("-k", type=int, default=4, help="chunks to retrieve")
    args = parser.parse_args()
    evaluate(args.answers, args.k)