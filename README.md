<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
  <img src="./assets/header-light.svg" alt="Rugved Agasti — Software Engineer, backend and distributed systems" width="100%">
</picture>

<samp>
  <a href="https://rugved.pages.dev">portfolio</a> ·
  <a href="https://www.linkedin.com/in/rugved-agasti-09350121b/">linkedin</a> ·
  <a href="https://x.com/Rugved_03">x</a> ·
  <a href="mailto:rugvedagasti7@gmail.com">email</a> ·
  <a href="https://rugved.pages.dev/Rugved_Agasti_Resume.pdf">résumé</a>
</samp>


I'm a backend engineer. I like the parts of a system nobody sees until they break: the gateway in front of every request, the webhook between two companies, the binary that has to work on someone else's machine.

- **Now** · Project Engineer at **Wipro**, on-site at **Cisco**, automating validation of Cisco MDS storage-networking switches (Python, Pytest, NX-OS) and tracing switch-level failures to root cause.
- **Before** · Backend intern at **Openleaf**, building Go and Node.js services on PostgreSQL and the courier and quick-commerce integrations behind them (DTDC, Zepto, Blinkit).
- **On the side** · developer tools and infrastructure in Go.

<!-- QUOTE:START -->
> *A distributed system is one in which the failure of a computer you didn&#x27;t even know existed can render your own computer unusable.*
>
> <sub>— Leslie Lamport, email to a DEC SRC bulletin board, 1987</sub>
<!-- QUOTE:END -->

### Selected work

| | What it is | Built with |
|---|---|---|
| **[TermAI](https://termai-rouge.vercel.app/)** <br><sub>released · v1.0</sub> | An AI client for the terminal, shipped as one Go binary for six platforms. Runs local models through Ollama or Gemini with your own key, takes piped output, files and git diffs as context, and refuses to read secrets. | Go |
| **[API Gateway](https://github.com/Rugved7/API-Gateway)** <br><sub>in development</sub> | A config-driven gateway: longest-prefix routing from YAML, JWT validation and per-client token-bucket rate limiting as composable middleware, request IDs and structured logs, behind NGINX. | Go · NGINX · Docker |
| **[Collaborative Code Review](https://github.com/Rugved7/collaborative-code-review)** <br><sub>in development</sub> | Real-time review for GitHub pull requests across five Go services: live comments and presence over Redis pub/sub and WebSockets, diffs cached in S3, analysis jobs on Lambda. | Go · PostgreSQL · Redis · AWS |
| **[StockSimX](https://github.com/Rugved7/StockSimX-)** | A multithreaded exchange simulator: concurrent traders feed per-symbol order books matched by price-time priority with partial fills. | Java 17 |

### Shipping

<!-- RECENT:START -->
<table><tr>
<td valign="top" width="38%">

**Latest releases**

<a href="https://github.com/Rugved7/releases/releases/tag/v1.0.0">TermAI v1.0.0</a> <sub>· Nov 2026</sub>

</td>
<td valign="top" width="62%">

**Recent commits**

<a href="https://github.com/Rugved7/rugved"><b>rugved</b></a> <sub>· Dec 2026</sub><br><a href="https://github.com/Rugved7/rugved/commit/07d966e249ec0f99c6e5e0229118e5410e7d4d9b"><sub>Redesign portfolio: pixel-art home, products, about, writing</sub></a><br><br><a href="https://github.com/Rugved7/Fintrack-AI"><b>Fintrack-AI</b></a> <sub>· Jun 2026</sub><br><a href="https://github.com/Rugved7/Fintrack-AI/commit/60ea45ee7b65bcb0c6d189c19c366cc64473a185"><sub>(init): Project setup done -&gt; moving to backend</sub></a><br><br><a href="https://github.com/Rugved7/Distributed-Algorithmic-Trading-Simulator"><b>Distributed-Algorithmic-Trading-Simulator</b></a> <sub>· Mar 2026</sub><br><a href="https://github.com/Rugved7/Distributed-Algorithmic-Trading-Simulator/commit/ef334d3b78f5df8cb623b0131e039d57d8bfae26"><sub>feat: Implement JdbcStrategyRepository for strategy management</sub></a><br><br><a href="https://github.com/Rugved7/UPI-Payments-app"><b>UPI-Payments-app</b></a> <sub>· Mar 2026</sub><br><a href="https://github.com/Rugved7/UPI-Payments-app/commit/0decb5bea78df3411b0111c62f5328a7ccc2de33"><sub>added the QR code generation and scanning QR feature</sub></a>

</td>
</tr></table>
<!-- RECENT:END -->

### Tools I reach for

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=go%2Cjava%2Cpy%2Cts%2Cbash%2Cpostgres%2Credis%2Cmongodb%2Ckafka%2Cdocker%2Ckubernetes%2Caws%2Cnginx%2Clinux%2Cgithubactions&theme=dark&perline=15">
  <img src="https://skillicons.dev/icons?i=go%2Cjava%2Cpy%2Cts%2Cbash%2Cpostgres%2Credis%2Cmongodb%2Ckafka%2Cdocker%2Ckubernetes%2Caws%2Cnginx%2Clinux%2Cgithubactions&theme=light&perline=15" alt="Go, Java, Python, TypeScript, Bash, PostgreSQL, Redis, MongoDB, Kafka, Docker, Kubernetes, AWS, NGINX, Linux, GitHub Actions" width="100%">
</picture>

<!-- WRITING:START -->
### Writing

- [Same Error, Different Time: How a Login Page Leaks Your Users](https://rugved.pages.dev/blog/login-timing-leak) <sub>· Dec 17, 2026</sub>
- [Refresh Tokens: Rotation and Reuse Detection](https://rugved.pages.dev/blog/refresh-token-rotation) <sub>· Dec 17, 2026</sub>
<!-- WRITING:END -->

### Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Rugved7/Rugved7/output/stats-dark.svg">
  <img src="https://raw.githubusercontent.com/Rugved7/Rugved7/output/stats-light.svg" alt="Contributions, streaks, repositories and most-used languages" width="100%">
</picture>

<sub>Stats and posts refresh daily via <a href=".github/workflows/profile.yml">a small GitHub Action</a>, generated from the GitHub API.</sub>
