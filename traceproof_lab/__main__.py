"""Run the synthetic conformance suite: python -m traceproof_lab."""
import json
from .scenarios import report
if __name__=='__main__':
    print(json.dumps(report(),indent=2))
