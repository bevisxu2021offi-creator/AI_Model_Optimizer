# V3.1 Design System

- Shared colors: ink `#182B28`, app surface `#F9FBFA`, secondary surface `#EDF4F1`, action and keyboard focus `#106758`.
- Use native system sans-serif controls and visible labels. Content uses a single hierarchy: product title, current task, recommendation, supporting evidence.
- Primary actions: one prominent Recommend action per surface. Put additional controls behind Advanced Options and evidence behind an explicit disclosure.
- States: explicit empty, working, recommendation, unavailable and reconnect states. Show missing usage as unavailable and mark preview and demo data.
- Use keyboard-operable controls, visible focus, text labels in addition to color, and bounded responsive controls. Mobile overflow is checked in browser QA; this does not imply full accessibility conformance.

References reviewed during the redesign: [Raycast](https://www.raycast.com/), [Linear](https://linear.app/), [Anthropic Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design), [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), [Vercel Agent Skills](https://github.com/vercel-labs/agent-skills), [Anthropic Webapp Testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing), [OpenAI Skills](https://github.com/openai/skills). Applied task-first entry, progressively disclosed parameters, named controls, simple status text and browser verification. No third-party installation script was run.
