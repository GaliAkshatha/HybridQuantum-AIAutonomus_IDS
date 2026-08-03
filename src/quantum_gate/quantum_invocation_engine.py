"""Quantum Invocation Engine calculating Quantum Verification Score (QVS)."""

from typing import List, Tuple, Dict, Any


class QuantumInvocationEngine:
    """Gating mechanism to decide if quantum verification is required based on Part 1 signals."""

    def __init__(
        self,
        w_uncertainty: float = 0.40,
        w_anomaly: float = 0.35,
        w_disagreement: float = 0.25,
        qvs_threshold: float = 0.50,
        confidence_low_threshold: float = 0.65,
        anomaly_high_threshold: float = 0.70,
        disagreement_high_threshold: float = 0.60
    ):
        self.w_uncertainty = w_uncertainty
        self.w_anomaly = w_anomaly
        self.w_disagreement = w_disagreement
        self.qvs_threshold = qvs_threshold

        self.confidence_low_threshold = confidence_low_threshold
        self.anomaly_high_threshold = anomaly_high_threshold
        self.disagreement_high_threshold = disagreement_high_threshold

    def evaluate(self, detection: Any) -> Tuple[bool, List[str], float]:
        """
        Evaluates DetectionResult and determines if quantum verification is needed.

        Args:
            detection: DetectionResult contract instance or dictionary.

        Returns:
            Tuple[bool, List[str], float]: (invoke_quantum, verification_reasons, qvs_score)
        """
        # Handle object attribute or dict lookup
        if isinstance(detection, dict):
            c_conf = detection.get("classical_confidence", 1.0)
            anom = detection.get("anomaly_score", 0.0)
            disagree = detection.get("model_disagreement", 0.0)
        else:
            c_conf = getattr(detection, "classical_confidence", 1.0)
            anom = getattr(detection, "anomaly_score", 0.0)
            disagree = getattr(detection, "model_disagreement", 0.0)

        uncertainty = 1.0 - max(0.0, min(1.0, float(c_conf)))
        anomaly = max(0.0, min(1.0, float(anom)))
        disagreement = max(0.0, min(1.0, float(disagree)))

        # Quantum Verification Score (QVS)
        qvs = (
            self.w_uncertainty * uncertainty +
            self.w_anomaly * anomaly +
            self.w_disagreement * disagreement
        )

        reasons: List[str] = []
        if c_conf < self.confidence_low_threshold:
            reasons.append("low_classical_confidence")
        if anom >= self.anomaly_high_threshold:
            reasons.append("high_anomaly")
        if disagree >= self.disagreement_high_threshold:
            reasons.append("model_disagreement")

        invoke_quantum = bool(qvs >= self.qvs_threshold or len(reasons) >= 2)

        if invoke_quantum and not reasons:
            reasons.append("elevated_qvs_score")

        return invoke_quantum, reasons, round(float(qvs), 4)