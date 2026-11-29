from evaluation.evaluator import evaluate_response


def test_evaluate_response_all_facts_present():
    # Test when all expected facts exist
    response = "Standard delivery takes 3-5 business days."
    expected_facts = ["3-5 business days"]
    assert evaluate_response(response, expected_facts)

def test_evaluate_response_missing_fact():
    # Test when an expected fact is missing
    response = "Standard delivery takes 3-5 days."
    expected_facts = ["3-5 business days"]

    assert not evaluate_response(response, expected_facts)


def test_evaluate_response_empty_expected_facts():
    # Test when expected_facts is empty
    response = "Any Response"
    expected_facts = []

    assert evaluate_response(response, expected_facts)