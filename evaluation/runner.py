from evaluation.dataset import EVALUATION_DATASET
from chatbot import chat
from evaluation.evaluator import evaluate_with_llm


def run_evaluation():
    results = []

    for item in EVALUATION_DATASET:
        question = item["question"]
        reference = item["reference"]
        expected_behavior = item["expected_behavior"]

        # Generate chatbot response
        messages = [
            {"role": "user", "content": question}
        ]
        chatbot_response = chat(messages)

        # Evaluate chatbot response
        evaluator_response = evaluate_with_llm(
            question, reference, chatbot_response, expected_behavior
        )

        # Store results
        results.append({
            "question": question,
            "reference": reference,
            "chatbot_response": chatbot_response,
            "evaluator_response": evaluator_response
        })

    return results


def calculate_metrics(results):

    if not results:
        raise ValueError("No evaluation results available.")

    avg_accuracy = sum(
        result["evaluator_response"]["accuracy"]
        for result in results
    ) / len(results)

    avg_groundedness = sum(
        result["evaluator_response"]["groundedness"]
        for result in results
    ) / len(results)

    avg_relevance = sum(
        result["evaluator_response"]["relevance"]
        for result in results
    ) / len(results)

    avg_overall = sum(
        result["evaluator_response"]["overall_score"]
        for result in results
    ) / len(results)

    return {
        "accuracy": avg_accuracy,
        "groundedness": avg_groundedness,
        "relevance": avg_relevance,
        "overall_score": avg_overall
    }

def identify_failures(results):
    failures = []

    for result in results:
        evaluation = result["evaluator_response"]
        if evaluation["overall_score"] < 4:
            failures.append({
                "question": result["question"],
                "chatbot_response": result["chatbot_response"],
                "evaluation": evaluation
            })

    return failures

if __name__ == "__main__":
    results = run_evaluation()

    print("\n========== Individual Results ==========")

    for result in results:
        print(f"\nQuestion: {result['question']}")
        print(f"Chatbot response: {result['chatbot_response']}")

        evaluation = result["evaluator_response"]

        print(f"Accuracy: {evaluation['accuracy']}/5")
        print(f"Groundedness: {evaluation['groundedness']}/5")
        print(f"Relevance: {evaluation['relevance']}/5")
        print(f"Overall: {evaluation['overall_score']}/5")
        print(f"Reason: {evaluation['reason']}")

    metrics = calculate_metrics(results)

    print("\n========== Evaluation Results ==========")

    for metric, score in metrics.items():
        print(f"{metric.capitalize()}: {score:.2f}/5")

    failures = identify_failures(results)

    if failures:
        print("\n========== Failures ==========")
        for failure in failures:
            print(f"\nQuestion: {failure['question']}")
            print(f"Chatbot response: {failure['chatbot_response']}")
            evaluation = failure['evaluation']
            print(f"Accuracy: {evaluation['accuracy']}/5")
            print(f"Groundedness: {evaluation['groundedness']}/5")
            print(f"Relevance: {evaluation['relevance']}/5")
            print(f"Overall: {evaluation['overall_score']}/5")
            print(f"Reason: {evaluation['reason']}")

    else:
        print("No failures found. All responses met the expected criteria.")
