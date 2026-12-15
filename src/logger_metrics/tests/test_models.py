import pytest
from logger_metrics.models import MetricDefinition

def test_metric_name_cannot_be_empty():
    with pytest.raises(ValueError):
        MetricDefinition(metric_name='', metric_description='Test description')


def test_metric_definition_stores_configuration():
    metric = MetricDefinition(
        metric_name='operation_duration_seconds',
        metric_description='Time spent processing an operation',
        metric_unit='seconds',
        label_names=('operation', 'status')
    )
    assert metric.metric_name == "operation_duration_seconds"
    assert metric.metric_description == "Time spent processing an operation"
    assert metric.metric_unit == "seconds"
    assert metric.label_names == ('operation', 'status')
