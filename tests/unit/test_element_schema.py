from web_agent.schemas.element_schema import ElementRecord

def test_element_schema_accepts_basic_element():
    item = ElementRecord(element_id="el_0001", tag="button", text="Save")
    assert item.tag == "button"
    assert item.state == {}
