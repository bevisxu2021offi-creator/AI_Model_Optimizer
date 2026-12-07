# Implementation and source review

- [ccusage](https://github.com/ccusage/ccusage) documents local JSONL collection and session summaries. The V2 adapters implement their own metadata projection. Claude Code uses a session/message ID and Codex uses usage events with repeated cumulative snapshots suppressed.
- [LiteLLM](https://github.com/BerriAI/litellm) illustrates normalized metadata and request cost accounting across providers. V2 accepts a provider-neutral metadata export without setting up a gateway or passing credentials.
- [OpenTelemetry Python](https://github.com/open-telemetry/opentelemetry-python) separates instrumentation and export. V2 keeps canonical metadata separate from parsers so a future telemetry exporter can be added without collecting prompts.
- [watchdog](https://github.com/gorakhargosh/watchdog) exposes filesystem events. V2 uses a periodic opt-in sync with a digest for each authorized file because events alone cannot establish whether a log row was already imported.
- No source code from these projects was copied. V2 collects no passwords, cookies, credentials, prompt bodies or responses. An edited or appended file is parsed again, and records merge on the stable source identity. Sync currently reads the full file to make the comparison.
- [VS Code Agent Skills](https://code.visualstudio.com/docs/agent-customization/agent-skills) supports project skills under `.github/skills`. V2 uses Playwright directly for its test assertions and screenshots. No global skill or third-party installer was added.
