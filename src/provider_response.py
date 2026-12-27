"""Strict, bounded JSON parsing for model-generated content."""
import json

class InvalidModelResponse(ValueError):
    def __init__(self):
        super().__init__("Invalid or incomplete model response; no material released")

def _unique_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise InvalidModelResponse()
        result[key]=value
    return result

def _reject_constant(_):
    raise InvalidModelResponse()

def parse_object(response, *, max_chars=150000):
    try:
        # The API is requested to return exactly one choice and a complete object.
        if len(response.choices)!=1:
            raise InvalidModelResponse()
        choice=response.choices[0]
        if getattr(choice,"finish_reason",None) != "stop" or getattr(choice.message,"refusal",None):
            raise InvalidModelResponse()
        content=choice.message.content
        if not isinstance(content,str) or not content.strip() or len(content)>max_chars:
            raise InvalidModelResponse()
        parsed=json.loads(content,object_pairs_hook=_unique_pairs,parse_constant=_reject_constant)
        if not isinstance(parsed,dict):
            raise InvalidModelResponse()
        return parsed
    except Exception:
        raise InvalidModelResponse() from None
