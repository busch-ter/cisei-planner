"""Local metric-cost browser, sharing the evaluation report controls."""
import copy
from .evaluation_view import EvaluationView


class MetricsView(EvaluationView):
    def __init__(self, metrics, *, language="en"):
        if not isinstance(metrics.get("metrics"), list):
            raise ValueError("Metric response requires a metrics list")
        self.metrics = copy.deepcopy(metrics)
        super().__init__({"_report_kind": "metrics", "result_edges": self.metrics["metrics"]}, language=language)


