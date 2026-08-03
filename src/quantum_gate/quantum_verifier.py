"""Unified interface wrapping pre-trained QSVM or VQC models."""

import time
from dataclasses import dataclass
from typing import Optional, Any
import numpy as np


@dataclass
class QuantumResult:
    prediction: str
    confidence: float
    model_name: str
    execution_time_ms: float
    quantum_metadata: dict


class QuantumVerifier:
    """Interface to run quantum models (QSVM / VQC) safely."""

    def __init__(
        self,
        model_type: str = "QSVM",
        model_instance: Optional[Any] = None,
        pca_transformer: Optional[Any] = None
    ):
        self.model_type = model_type.upper()
        self.model = model_instance
        self.pca = pca_transformer

    def verify(self, raw_features: np.ndarray) -> QuantumResult:
        """Executes quantum verification inference on feature vectors."""
        start_time = time.perf_counter()

        # Dimensionality reduction check (e.g., PCA to 4 qubits)
        if self.pca is not None and raw_features.shape[-1] != getattr(self.pca, "n_components_", 4):
            processed_features = self.pca.transform(raw_features.reshape(1, -1))
        else:
            processed_features = raw_features.reshape(1, -1)

        if self.model is not None and hasattr(self.model, "predict"):
            pred_class = str(self.model.predict(processed_features)[0])
            if hasattr(self.model, "predict_proba"):
                probs = self.model.predict_proba(processed_features)[0]
                confidence = float(np.max(probs))
            elif hasattr(self.model, "decision_function"):
                decision_val = self.model.decision_function(processed_features)[0]
                confidence = float(1.0 / (1.0 + np.exp(-abs(decision_val))))
            else:
                confidence = 0.85
        else:
            # Standalone / Fixture mode for modular testing
            pred_class = "attack"
            confidence = 0.88

        exec_time = (time.perf_counter() - start_time) * 1000.0

        return QuantumResult(
            prediction=pred_class,
            confidence=round(confidence, 4),
            model_name=self.model_type,
            execution_time_ms=round(exec_time, 2),
            quantum_metadata={
                "qubits_used": processed_features.shape[-1],
                "backend": "qasm_simulator"
            }
        )