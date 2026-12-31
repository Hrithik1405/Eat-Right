
import json
import urllib.request
import urllib.error


API_URL = "http://127.0.0.1:8000/chat"


def call_api(question):

    payload = json.dumps({
        "question": question
    }).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


def evaluate():

    with open(
        "evaluation/test_questions.json",
        "r",
        encoding="utf-8"
    ) as file:

        test_cases = json.load(file)

    passed = 0
    failed = 0

    print("\n========== EAT RIGHT AI EVALUATION ==========")

    for index, test in enumerate(test_cases, start=1):

        question = test["question"]
        expected = test["expected_answer"].lower()
        expected_type = test["expected_type"]

        print(f"\nTEST {index}: {question}")

        try:

            result = call_api(question)

            answer = result["answer"].lower()
            query_type = result["query_type"]
            # Check whether the retrieved sources contain expected evidence
            source_target = test.get("must_contain_source")

            if source_target:

                source_text = " ".join(
                    source["content"]
                    for source in result["sources"]
                ).lower()

                retrieval_passed = source_target.lower() in source_text

            else:
                retrieval_passed = True

            # Check query routing
            routing_passed = query_type == expected_type

            # Check expected answer
            if expected == "i don't know.":
                answer_passed = (
                    "don't know" in answer
                    or "do not know" in answer
                )

            else:
                expected_terms = [
                    term.strip()
                    for term in expected.split(";")
                ]

                answer_passed = all(
                    term in answer
                    for term in expected_terms
                )

            test_passed = (
            routing_passed
            and answer_passed
            and retrieval_passed
        )
            print("Retrieval evidence:", "PASS" if retrieval_passed else "FAIL")

            if test_passed:
                passed += 1
                status = "PASS"
            else:
                failed += 1
                status = "FAIL"

            print("Expected:", test["expected_answer"])
            print("Actual:", result["answer"])
            print("Query type:", query_type)
            print("Sources returned:", len(result["sources"]))
            print("Result:", status)

        except Exception as error:

            failed += 1
            print("Result: ERROR")
            print("Error:", error)

    total = passed + failed

    print("\n========== EVALUATION SUMMARY ==========")
    print("Total tests:", total)
    print("Passed:", passed)
    print("Failed:", failed)

    if total:
        print(
            "Accuracy:",
            round((passed / total) * 100, 2),
            "%"
        )


if __name__ == "__main__":
    evaluate()
