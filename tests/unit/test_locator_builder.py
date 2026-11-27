from web_agent.extraction.locator_builder import build_locator_candidates

def test_locator_candidates_include_label_and_id():
    result = build_locator_candidates("input", {"id":"email"}, "textbox", "Email", None, "")
    assert {"strategy":"label","value":"Email"} in result
    assert {"strategy":"css","value":"#email"} in result


def test_locator_candidates_include_name_and_test_id():
    result = build_locator_candidates(
        "input",
        {"name": "username", "data-testid": "login-name"},
        "textbox",
        "Username",
        None,
        "",
    )
    assert {"strategy": "test_id", "value": "login-name"} in result
    assert {"strategy": "name", "value": "username"} in result
