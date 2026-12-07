# V3.1 baseline UX audit

Baseline `0900b49`, clean working tree before creating `v3.1-ux-release`. Main entry is app.py. Native launch scripts are in the repository root, plugins in extensions, and research fixtures in data, experiments and submission. The baseline ran against a throwaway SQLite database in Edge. These are scripted observation times, excluding human reading and typing. Screenshots are in [before](screenshots/v3_1/before/).

| Goal | Baseline steps and friction | Observed seconds | Change |
|---|---|---:|---|
| Install and open | Terminal install, then local URL. The earlier installer-started process exited when its parent session ended. | Page 2.06 after server ready | Launch lifecycle and recovery |
| First recommendation | One click with sample text. Nine navigation entries plus evidence and numeric parameters competed with the task. One normal task entry is needed. | 0.25 from click | Focused page and collapsible controls |
| ChatGPT, Claude, Gemini web | Load unpacked, copy ID, launch bridge in terminal, copy token, pair, grant each site, reload chat | Unmeasured on live accounts | Embedded bridge and pairing in Settings |
| Claude Code, Codex, Gemini CLI | Find correct folder, navigate to Settings, enter path, enable, save, sync | Settings 0.11. Live logs not opened | Dedicated connection section and suggested paths |
| Today's tokens | Sidebar AI Usage, select range; no data clearly disclosed | Navigation 0.12 | My Usage and calendar periods |
| History, personal recommendations and feedback | Separate History and Insights pages. Model feedback entry requires choosing exact ID | Navigation 0.14 | My Usage history and feedback on the result |
| Cost report | AI Usage showed actual and estimated amounts plus metadata export. No narrative report action | Unmeasured | Local HTML report |
| Update models | Catalog check under Settings; raw status | Unmeasured | Group and explain coverage |
| Pause collection | Change source toggle and save | Unmeasured | Explicit connection controls |
| Delete data | Settings, filters and dedicated confirm control | Unmeasured | Keep confirmation and privacy grouping |
| Restart | Stop/start scripts. The temporary launchd workaround was outside app lifecycle | Unmeasured | Consistent supervised lifecycle |
| Start Demo and present | Separate Demo launcher and technical navigation, sample collectors, preset, batch and research | Unmeasured | Guided sequence with separate database |

Before captures show dense first-run controls, a separate feedback/history surface and settings spanning multiple unrelated tasks. Captures are desktop only and do not establish accessibility conformance.
