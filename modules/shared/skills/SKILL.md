---
name: qwen-web-arwaky
description: >
  Automate Qwen AI Web (chat.qwen.ai) with the Qwen3.8-Max intelligence model —
  zero API keys, persistent browser sessions. Use when an AI agent needs to send
  prompts, review code, or analyze document attachments via CLI or MCP tools.
version: 6.7.0
---

# Qwen Web Automation Skill Guide

Use this skill when an AI agent needs to send prompts or document files to
**Qwen AI (`chat.qwen.ai`)** and receive complete responses via MCP tools or
CLI commands.

---

## 1. Quick Reference: MCP Tools & CLI Commands

| Action | MCP Tool | CLI Command (`qwa` / `qwen-web-arwaky`) |
| :--- | :--- | :--- |
| Direct text prompt | `process_direct_prompt` | `qwa prompt direct -t "<prompt>" [-o <out>]` |
| Prompt file only | `process_prompt_file_only` | `qwa prompt file -i <prompt.md> [-o <out>]` |
| Prompt with attachment | `process_prompt_with_attachment` | `qwa prompt attach -i <prompt.md> -a <file> [-o <out>]` |
| Check session health | `check_session` | `qwa session health` |
| Sync session pool from Brave | `check_session` (next_action: `sync`) | `qwa session sync` |
| Reset session | `delete_session` | `qwa session remove <name>` |
| Initialize workspace | `init` | `qwa init` |

> **File conventions:** Place inputs under `.qwen-web-arwaky/input/` and
outputs under `.qwen-web-arwaky/output/`. Always append a timestamp to output
filenames (e.g., `arch_review_$(date +%Y%m%d_%H%M%S).md` in CLI or
`YYYYMMDD_HHMMSS` in MCP) to prevent overwriting results from previous
runs.

---

## 2. Usage by Use Case

### Use Case 1: Quick Inline Prompt / Question

Use for fast queries, factual explanations, or one-off code generation where no
external files are needed.

**MCP:**

```json
{
  "prompt": "Explain the difference between optimistic and pessimistic locking in
3 concise bullet points with a brief Python example.",
  "headless": true
}
```

**CLI:**

```bash
qwa prompt direct -t "Explain optimistic vs pessimistic locking" -o
.qwen-web-arwaky/output/locking_$(date +%Y%m%d_%H%M%S).md --headless
```

### Use Case 2: Complex Task from a Prompt File

Use for multi-step instructions, complex refactor specs, or long prompts authored in a Markdown file.

**MCP:**

```json
{
  "input_file": ".qwen-web-arwaky/input/refactor_task.md",
  "output_file": ".qwen-web-arwaky/output/refactor_result_20260911_133000.md",
  "headless": true
}
```

**CLI:**

```bash
qwa prompt file -i .qwen-web-arwaky/input/refactor_task.md -o \
  .qwen-web-arwaky/output/refactor_result_$(date +%Y%m%d_%H%M%S).md --headless
```

### Use Case 3: Code Audit or Document Analysis with Attachment

Use when the prompt requires analyzing a codebase export, technical document, log
file, or PDF spec (supported: `.pdf`, `.md`, `.txt` up to 100 MB).

**MCP:**

```json
{
  "prompt_file": ".qwen-web-arwaky/input/audit_spec.md",
  "attachment_file": ".qwen-web-arwaky/input/codebase_export.md",
  "output_file": ".qwen-web-arwaky/output/audit_findings_20260911_133000.md",
  "headless": true
}
```

**CLI:**

```bash
qwa prompt attach -i .qwen-web-arwaky/input/audit_spec.md -a \
.qwen-web-arwaky/input/codebase_export.md -o \
.qwen-web-arwaky/output/audit_findings_$(date +%Y%m%d_%H%M%S).md --headless
```

### Use Case 4: Standard Reviews Using Built-in Role Templates

Instead of writing a custom prompt file, you can pass a built-in role template name directly as the prompt input:

- `business-analyst`: Business problem, process model, acceptance criteria, stakeholder alignment, UAT.

- `system-analyst`: Technical behavior, data model, API contract, sequences, requirement traceability.

- `ui-ux-designer`: User journey, wireframes, design system, accessibility, interface states.

- `software-architect`: Module boundaries, integration patterns, scalability, standards, tech debt.

- `backend-engineer`: Server API, database schema, business rules, performance, backend tests.

- `frontend-engineer`: UI components, client state, API consumption, responsiveness, component tests.

- `product-engineer`: Delivery tracking, cross-team dependencies, blockers, demo prep, release readiness.

- `qa-engineer`: Test strategy, functional/regression, automation, defects, quality metrics.

- `security-engineer`: Threat model, auth standards, vuln scan, privacy/encryption, incident protocol.

- `devops-engineer`: CI/CD pipeline, infra provisioning, deployment/rollback, observability, incident response.

**MCP:**

```json
{
  "prompt_file": "backend-engineer",
  "attachment_file": "src/api/auth.py",
  "output_file": ".qwen-web-arwaky/output/auth_review_20260911_133000.md"
}
```

**CLI:**

```bash
qwa prompt attach -i backend-engineer -a src/api/auth.py -o \
.qwen-web-arwaky/output/auth_review_$(date +%Y%m%d_%H%M%S).md --headless
qwa prompt attach -i software-architect -a README.md -o \
.qwen-web-arwaky/output/arch_review_$(date +%Y%m%d_%H%M%S).md --headless
```

---

### Use Case 5: Session Sync & Health

The session pool mirrors the discovered Brave browser profiles; there is no
manual login or CAPTCHA step.

1. **Check session health:**
   - MCP: call `check_session`
   - CLI: `qwa session health`
2. **Sync the pool from Brave (run when `check_session` reports `AUTH_REQUIRED`):**
   - CLI: `qwa session sync`
   - MCP: `check_session` returns `next_action: "sync"`; re-run after syncing.
3. **Reset session profile (if corrupted):**
   - MCP: `delete_session` with `{"confirm": true}`
   - CLI: `qwa session remove <name>`

---

### Use Case 6: Workspace Initialization

Use when provisioning `.qwen-web-arwaky/` workspace directories and sample configuration in a new project.

**MCP:**

```json
{
  "target_dir": "."
}
```

**CLI:**

```bash
qwa init
```

---

## 3. Prompt Engineering for Complete, Un-Truncated Output

To ensure Qwen produces complete code without placeholders or omitted sections:

1. **Specify an explicit Output Contract:** Define exact required section titles and expected markdown formatting.
2. **Forbid truncation explicitly:** Include this clause in your prompt:
   > *"Output every file COMPLETE and VERBATIM inside fenced code blocks with
   language tags. Never use ellipses (`...`), placeholder comments
   (`// rest unchanged`), or omit code."*
3. **Reason first, code second:** Request an analysis or plan before the
   implementation code so the model thinks before writing.
4. **Put large context into attachments:** Keep the prompt file focused on
   instructions; provide code, logs, and schemas as attachments.
5. **Add a self-verification step:** Instruct the model to verify that no
   placeholders exist and all requested items are satisfied before completing.

---

## 4. Error Handling & Recovery

| Error / Condition | Cause | Action |
| :--- | :--- | :--- |
| `AuthRequiredError` / `AUTH_REQUIRED` | Session expired or cookies missing | Run `qwa session sync` (CLI) to mirror the Brave profiles into the pool, then retry. |
| `OutputValidationError` (CAPTCHA) | Bot verification challenge | Run `qwa session sync` to refresh the pool from a signed-in Brave profile, then retry. |
| `NetworkTimeoutError` | Temporary network latency | Retry the request; if persistent, verify internet connection via `qwa doctor`. |
| `FileValidationError` / `FILE_NOT_FOUND` | Missing, unreadable, or file > 100 MB | Verify file path, permissions, and ensure file size is under 100 MB. |
| `CircuitBreakerOpenError` | Repeated consecutive failures | Wait 30 seconds before sending next request. |
| `VALIDATION_ERROR` (MCP) | Invalid tool parameter | Check error `field` in response and correct the argument payload. |
