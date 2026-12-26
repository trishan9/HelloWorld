---
name: helloworld
description: Look up tested programming knowledge and run code safely. Use when writing code in an unfamiliar language, using a recent or unfamiliar API, choosing an algorithm, data structure or machine learning approach, or fixing a compiler or runtime error.
---

# HelloWorld

Requires the `helloworld` command. If it is missing, tell the user; do not install it yourself.

1. **Unfamiliar language:** run `helloworld learn <language> --step 1` and continue only while you need more.
2. **Unfamiliar API:** run `helloworld search -g <language> <keywords>`, then `helloworld show <card id>` for the best match. Do not load more than three cards.
3. **Unsure which algorithm or model fits:** run `helloworld learn algorithms` or `helloworld learn machine-learning`. Each line says when to use a technique. Open one card with `helloworld show`.
4. **Write** the complete program.
5. **Run it** with `helloworld run <language> <file>`. It runs in a sandbox without network or installed packages, so use the project's own test command for project code.
6. **If it fails**, pipe the error to `helloworld diagnose -g <language>`. Fix the cause, then run it again. After three failed attempts, stop and explain what you found.

`helloworld guides` lists what is available. If nothing matches, use official documentation rather than guessing.
