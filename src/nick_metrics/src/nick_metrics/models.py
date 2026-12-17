
class MetricDefinition:
    def __init__(
        self,
        metric_name: str,
        metric_description: str,
        metric_unit: str = "",
        label_names: tuple[str, ...] = (),
        metadata: dict[str, object] | None = None
    ) -> None:
        if not metric_name.strip():
            raise ValueError("Metric name cannot be empty")

        self.metric_name = metric_name
        self.metric_description = metric_description
        self.metric_unit = metric_unit
        self.label_names = label_names
        if metadata is not None:
            self.metadata = metadata.copy()
        else:
            self.metadata = {}
