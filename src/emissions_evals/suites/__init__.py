"""The four eval suites. Each one loads cases, builds a prompt, scores answers."""

from .anomaly import AnomalySuite
from .base import Suite
from .calculate import CalculateSuite
from .classify import ClassifySuite
from .extract import ExtractSuite

SUITES: dict[str, type[Suite]] = {
    s.name: s for s in (ClassifySuite, CalculateSuite, ExtractSuite, AnomalySuite)
}

__all__ = ["SUITES", "Suite"]
