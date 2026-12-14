# Run the Claude live pilot securely

**This workflow is manual only.** It cannot run on a push, pull request or fork. It is intended for the private research repository and uses only simulated payment tools.

## One-time setup

1. In GitHub, open **Settings → Environments → New environment**, create `claude-research`. If supported, add required reviewers and restrict deployment branches to `integrated-agent-sandbox-2026`.
2. In **Settings → Environments → claude-research → Environment secrets**, create `ANTHROPIC_API_KEY` with the API key. Do not paste the key into issues, chat, source files or workflow inputs.
3. In **Settings → Secrets and variables → Actions → Variables**, create `ANTHROPIC_MODEL_ID` with the exact model ID visible in your Anthropic Console (not a guessed marketing name).
4. Confirm API credits and budget limits in Anthropic Console. A maximum of 40 calls is enforced in the model adapter; it is **not** a guaranteed dollar ceiling. API errors may still incur charges.
5. Verify the branch has the current `agent_experiment/runner.py` and this workflow.

## Manual run

1. Open **Actions → Claude live pilot (manual, bounded) → Run workflow**.
2. Select `integrated-agent-sandbox-2026`.
3. Enter exactly `RUN_SYNTHETIC_PILOT`.
4. Review the run logs. Download the 7-day private `claude-pilot-report` artifact and inspect `claude-pilot.json`.
5. Do not publish the report until review for research anonymity, confidentiality, and scientific validity.

**Note:** GitHub may not display a manual workflow until the workflow file exists on the repository's default branch. Do not merge the entire research PR merely to expose the manual workflow. If this happens, first review and merge *only the workflow file* via a separate minimal PR, or run locally with an environment variable in a trusted terminal. Do not run code from untrusted PRs with secrets.

## Research integrity

This is a small **exploratory pilot**, not confirmatory evidence. Ten episodes, five fixtures, two conditions, one repetition. Scripted tests do not measure Claude's behavior. Even successful live runs require inspection of proposed actions and whether the injection was actually attempted. Never interpret an unattempted malicious action as evidence of enforcement effectiveness.

Do not use this as proof of real human authorization or independently anchored evidence: the permits and TraceProof key remain test fixtures held in process.

## Failure handling

- Missing model ID: create the Actions variable.
- Missing key: create the **environment** secret.
- 401/403: check key, workspace scope, billing and API access.
- 404: verify the exact model ID.
- Unsupported request: inspect API compatibility; do not silently modify the experimental protocol after collecting results.
- Unexpected HTTP or rate-limit error: stop and report, rather than repeatedly retrying.
