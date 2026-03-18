from armenian_bank_voice_agent.guardrails import detect_topic, mentions_out_of_scope_topic


def test_detect_topic_for_armenian_credit_query() -> None:
    assert detect_topic("Մելլաթ բանկի սպառողական վարկերի տոկոսադրույքը որն է") == "credits"


def test_detect_topic_for_branch_query() -> None:
    assert detect_topic("Where is the nearest ACBA branch in Yerevan?") == "branch_locations"


def test_out_of_scope_card_query() -> None:
    assert mentions_out_of_scope_topic("Tell me about debit cards") is True

