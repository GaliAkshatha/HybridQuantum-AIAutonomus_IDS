"""Decision Fusion Engine synthesizing Classical and Quantum outputs."""

from typing import Optional, Dict, Any


class DecisionFusionEngine:
    """Combines classical AI signals and optional quantum verification into a HybridDecision payload."""

    def __init__(self, quantum_override_threshold: float = 0.80, min_confirmed_confidence: float = 0.70):
        self.quantum_override_threshold = quantum_override_threshold
        self.min_confirmed_confidence = min_confirmed_confidence

    def fuse(
        self,
        detection: Any,
        quantum_result: Optional[Any],
        reasons: list,
        qvs_score: float
    ) -> Dict[str, Any]:

        # Extract values cleanly whether detection is a dict or a dataclass
        if isinstance(detection, dict):
            sample_id = detection.get("sample_id", "unknown")
            c_pred = detection.get("classical_prediction", "normal")
            c_conf = float(detection.get("classical_confidence", 0.0))
            anom = float(detection.get("anomaly_score", 0.0))
            disagree = float(detection.get("model_disagreement", 0.0))
            metadata = detection.get("metadata", {})
        else:
            sample_id = getattr(detection, "sample_id", "unknown")
            c_pred = getattr(detection, "classical_prediction", "normal")
            c_conf = float(getattr(detection, "classical_confidence", 0.0))
            anom = float(getattr(detection, "anomaly_score", 0.0))
            disagree = float(getattr(detection, "model_disagreement", 0.0))
            metadata = getattr(detection, "metadata", {})

        evidence = {
            "classical_confidence": round(c_conf, 4),
            "anomaly_score": round(anom, 4),
            "model_disagreement": round(disagree, 4),
            "qvs_score": qvs_score
        }

        # Path A: Quantum Verification SKIPPED
        if quantum_result is None:
            if c_conf >= self.min_confirmed_confidence and anom < 0.50:
                status = "normal" if c_pred == "normal" else "confirmed"
            else:
                status = "uncertain"

            return {
                "schema_version": "1.0",
                "sample_id": sample_id,
                "final_prediction": c_pred,
                "final_confidence": round(c_conf, 4),
                "quantum_used": False,
                "quantum_model": None,
                "quantum_prediction": None,
                "quantum_confidence": None,
                "verification_reason": reasons,
                "decision_status": status,
                "evidence": evidence,
                "metadata": metadata
            }

        # Path B: Quantum Verification EXECUTED
        q_pred = quantum_result.prediction
        q_conf = quantum_result.confidence

        if q_pred == c_pred:
            # Agreement boost
            final_pred = q_pred
            final_conf = min(1.0, round(max(c_conf, q_conf) + 0.05, 4))
            status = "normal" if final_pred == "normal" else "confirmed"
        else:
            # Disagreement resolution
            if q_conf >= self.quantum_override_threshold:
                final_pred = q_pred
                final_conf = q_conf
                status = "confirmed"
            else:
                final_pred = c_pred
                final_conf = round(c_conf * 0.85, 4)
                status = "uncertain"

        q_meta = getattr(quantum_result, "quantum_metadata", {})

        return {
            "schema_version": "1.0",
            "sample_id": sample_id,
            "final_prediction": final_pred,
            "final_confidence": final_conf,
            "quantum_used": True,
            "quantum_model": quantum_result.model_name,
            "quantum_prediction": q_pred,
            "quantum_confidence": q_conf,
            "verification_reason": reasons,
            "decision_status": status,
            "evidence": evidence,
            "metadata": {**metadata, **q_meta}
        }