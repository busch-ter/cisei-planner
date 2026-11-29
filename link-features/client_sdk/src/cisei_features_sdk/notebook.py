"""Optional Jupyter display adapter. Every operation still returns its result."""
from functools import wraps
from IPython.display import display, JSON
from .client import FeaturesClient, APIResult

class FeaturesNotebook:
    def __init__(self, base_url="http://features:8080", *, client=None, **kwargs):
        self.client = client if client is not None else FeaturesClient(base_url, **kwargs)

    def __getattr__(self, name):
        value = getattr(self.client, name)
        if not callable(value):
            return value
        @wraps(value)
        def call(*args, display_result=True, **kwargs):
            result = value(*args, **kwargs)
            if display_result and isinstance(result, APIResult):
                payload = result.payload
                display(JSON(payload) if isinstance(payload, (dict, list)) else payload)
            return result
        return call
