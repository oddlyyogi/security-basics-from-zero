import json

def load_notes(data):
    notes = json.loads(data)
    if not isinstance(notes, list):
        raise ValueError("expected a list of notes")
    for body in notes:
        if not isinstance(body, str) or len(body) > 2000:
            raise ValueError("notes must be text, 2000 characters max")
    return notes
