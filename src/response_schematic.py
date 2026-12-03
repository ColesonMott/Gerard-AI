RESPONSE_SCHEMATIC = {
    "type": "object",
    "properties": {
        "response": {
            "type": "string"
        },
        "should_reflect": {
            "type": "boolean"
        },
        "expect_response": {
            "type": "boolean"
        }
    },
    "required": [
        "response",
        "should_reflect",
        "expect_response"
    ]
}
