#!/bin/bash
# Pre-flight Governance Guardrail
# Usage: ./tools/guardrail.sh <command> <yaml> <acf> [args...]

if [ "$#" -lt 3 ]; then
    echo "Usage: ./tools/guardrail.sh <tool_bin> <yaml_spec> <acf_file> [extra_args...]"
    exit 1
fi

TOOL=$1
YAML=$2
ACF=$3
shift 3

echo "🛡️  GOVERNANCE CHECK: Validating proposal against Golden Truth..."
python3 tools/spec_sync.py "$YAML" "$ACF"
SYNC_STATUS=$?

if [ $SYNC_STATUS -ne 0 ]; then
    echo "🛑 GOVERNANCE BLOCK: The current ACF or proposed manual changes violate the project specification."
    echo "Please fix the ACF in Plane Maker to match the YAML before continuing."
    
    # Check for force flag (Emergency use only)
    for arg in "$@"; do
        if [ "$arg" == "--force-governance" ]; then
            echo "⚠️  BYPASSING GOVERNANCE: Force flag detected. Logging breach to audit trail."
            echo "$(date) - GOVERNANCE_BYPASS - Tool: $TOOL - Spec: $YAML" >> governance_audit.log
            # Proceed anyway
            exec "$TOOL" "$YAML" "$ACF" "$@"
        fi
    done
    
    exit 1
fi

echo "✅ GOVERNANCE PASSED. Executing tool: $TOOL"
exec "$TOOL" "$YAML" "$ACF" "$@"
