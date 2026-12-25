---
name: muse-dashboard
description: Open the local Muse2API Dashboard on Windows with user confirmation.
user-invocable: true
disable-model-invocation: true
---

Use the muse-ai MCP tool `muse_open_dashboard` once with no arguments. If deferred, use ToolSearch to find it. The user decides in a Windows dialog whether to launch the Dashboard helper, which replaces their clipboard contents.

Report only the tool status. When started, ask the user to paste with Ctrl+V in **Admin key** on the local Dashboard and select **Sign in**. If cancelled, stop. If the tool is unavailable, suggest using the **Muse2API Dashboard** desktop shortcut. Never access .env, read clipboard contents or request a key in chat. Answer in the user's language.
