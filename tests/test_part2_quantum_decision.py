"""Unit tests for Part 2 Quantum Gate, Verifier, and Fusion."""

import pytest
import numpy as np
from src.quantum_gate.quantum_invocation_engine import QuantumInvocationEngine
from src.quantum_gate.quantum_verifier import QuantumVerifier
from src.decision.decision_fusion import DecisionFusionEngine


@pytest.fixture
def high_confidence_normal():
    return {
        "schema_version": "1.0",
        "sample_id": "test_001",
        "classical_prediction": "normal",
        "classical_confidence": 0.95,
        "class_probabilities": {"normal": 0.95, "attack": 0.05},
        "anomaly_score": 0.10,
        "model_disagreement": 0.05,
        "metadata": {}
    }


@pytest.fixture
def uncertain_attack():
    return {
        "schema_version": "1.0",
        "sample_id": "test_002",
        "classical_prediction": "attack",
        "classical_confidence": 0.52,
        "class_probabilities": {"normal": 0.48, "attack": 0.52},
        "anomaly_score": 0.82,
        "model_disagreement": 0.75,
        "metadata": {}
    }


def test_qvs_skips_high_confidence(high_confidence_normal):
    engine = QuantumInvocationEngine()
    invoke, reasons, qvs = engine.evaluate(high_confidence_normal)
    assert invoke is False
    assert len(reasons) == 0


def test_qvs_triggers_on_uncertainty(uncertain_attack):
    engine = QuantumInvocationEngine()
    invoke, reasons, qvs = engine.evaluate(uncertain_attack)
    assert invoke is True
    assert "low_classical_confidence" in reasons
    assert "high_anomaly" in reasons


def test_decision_fusion_output_contract(uncertain_attack):
    engine = QuantumInvocationEngine()
    verifier = QuantumVerifier(model_type="QSVM")
    fusion = DecisionFusionEngine()

    invoke, reasons, qvs = engine.evaluate(uncertain_attack)
    q_result = verifier.verify(np.random.randn(4))
    decision = fusion.fuse(uncertain_attack, q_result, reasons, qvs)

    assert decision["schema_version"] == "1.0"
    assert decision["quantum_used"] is True
    assert decision["decision_status"] in ["confirmed", "uncertain", "normal"]
    assert "qvs_score" in decision["evidence"]