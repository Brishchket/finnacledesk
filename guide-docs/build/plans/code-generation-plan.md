# Code generation plan: Module 6

## Steps

- [x] Read the end of `evals/scenarios.yaml` to see the exact formatting and indentation of existing receipt cases
- [x] Add the `receipt-normal` case after the `manager-decides` case with proper YAML structure
- [x] Add the `receipt-hidden-instruction` case after `receipt-normal`
- [x] Run `uv run pytest tests/test_module6.py` to verify both cases exist and pass
- [x] Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass
- [x] Run `uv run pytest` to confirm all earlier modules still work
- [x] Write test report with quoted output from all three test runs
