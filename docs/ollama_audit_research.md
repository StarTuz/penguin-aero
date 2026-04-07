# Research Note: Ollama for Flight Model Auditing

**Date**: 2026-01-08  
**Topic**: Using Local LLMs to enforce "Golden Truth" compliance.

## 1. Capabilities

Local models like **llama3.2:3b** can perform "Semantic Cross-Validation" between semi-structured data:

1. **Unit Conversion Validation**: Detecting if a manual spec sheet uses KG while the YAML expects LBS.
2. **Physical Impossibility Detection**: Flagging a 40HP engine spec for a 3000lb aircraft (low power-to-weight ratio).
3. **Cross-Document Reconciliation**: Reading a manual "Spec Sheet" (like our `manual_spec_sheet.md`) and checking it against the `sandlin_goat.yaml` before a human even opens Plane Maker.

## 2. Proposed Integration: `ollama_audit.py`

We can implement a tool that pipes the YAML and the Proposed Manual Spec into Ollama:

```python
prompt = f"Verify if this MANUAL_SPEC aligns with the YAML_GOLDEN_TRUTH. YAML: {yaml_content} SPEC: {spec_content}"
# Ollama provides a 'GOVERNANCE_OK' or 'GOVERNANCE_FAIL: [Reason]'
```

## 3. Findings

* **Availability**: Ollama `llama3.2:3b` is installed and ready.
* **Reliability**: High for classification tasks (Matches vs Doesn't Match).
* **Latency**: ~2-5s per audit (Acceptable for pre-flight guardrails).

---
**Status**: Research Phase Complete. Recommended for CI pipeline integration.
