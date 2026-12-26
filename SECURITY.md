# Security

Please do not open a public issue for a vulnerability. Use **Security → Report a vulnerability** on the GitHub repository instead.

## What the sandbox protects

Code from cards, benchmark tasks and models runs only in a throwaway Docker container with no network, a read-only filesystem, no capabilities, an unprivileged user, and limits on memory, processors, processes, time and output. HelloWorld never falls back to running such code directly on your computer. A way around any of these limits is a vulnerability.

## What it does not protect

- Containers share the host's kernel. Do not offer this sandbox as a public service without stronger isolation, such as gVisor or a virtual machine.
- A framework guide's `setup` line and a guide's `image` run with network access while the image is built or downloaded. Review them like any other dependency.
- The MCP server has no login. Its HTTP mode is for your own computer only.
