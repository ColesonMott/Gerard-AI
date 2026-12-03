REFLECTION_SCHEMATIC = {
    "type": "object",
    "properties": {
        "actions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "enum": ["add", "update"]
                    },
                    "id": {
                        "type": ["integer", "null"]
                    },
                    "category": {
                        "type": "string",
                        "enum": [
                            "personal",
                            "preference",
                            "relationship",
                            "knowledge",
                            "project",
                            "goal",
                            "task",
                            "event",
                            "routine",
                            "instruction",
                            "reflection"
                        ]
                    },
                    "content": {
                        "type": "string"
                    },
                    "importance": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 10
                    }
                },
                "required": [
                    "action",
                    "id",
                    "category",
                    "content",
                    "importance"
                ]
            }
        }
    },
    "required": ["actions"]
}
