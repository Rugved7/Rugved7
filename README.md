<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg">
  <img src="./assets/header-light.svg" alt="Rugved Agasti — Software Engineer, backend and distributed systems" width="100%">
</picture>

[Portfolio](https://rugved-batcave.vercel.app) · [Writing](https://rugved-batcave.vercel.app/blog) · [LinkedIn](https://www.linkedin.com/in/rugved-agasti-09350121b/) · [X](https://x.com/Rugved_03) · [Email](mailto:rugvedagasti7@gmail.com) · [Résumé](https://rugved-batcave.vercel.app/Rugved_Agasti_Resume.pdf)

I'm a backend engineer. I like the parts of a system that nobody sees until they break: the gateway in front of every request, the webhook between two companies, the binary that has to work on someone else's machine.

Right now I'm a **Project Engineer at Wipro**, on-site at **Cisco**, automating validation of Cisco MDS storage-networking switches with Python and Pytest and tracing switch-level failures to their root cause. Before that I was a **backend intern at Openleaf**, building Go and Node.js services on PostgreSQL and the courier and quick-commerce integrations behind them (DTDC, Zepto, Blinkit).

Outside work I build in Go, mostly developer tools and infrastructure, and write about what I learn along the way.

### Selected work

| | What it is | Built with |
|---|---|---|
| **[TermAI](https://termai-rouge.vercel.app/)** <br><sub>released · v1.0</sub> | An AI client for the terminal, shipped as one Go binary for six platforms. Runs local models through Ollama or Gemini with your own key, takes piped output, files and git diffs as context, and refuses to read secrets. | Go |
| **[API Gateway](https://github.com/Rugved7/API-Gateway)** <br><sub>in development</sub> | A config-driven gateway: longest-prefix routing from YAML, JWT validation and per-client token-bucket rate limiting as composable middleware, request IDs and structured logs, behind NGINX. | Go · NGINX · Docker |
| **[Collaborative Code Review](https://github.com/Rugved7/collaborative-code-review)** <br><sub>in development</sub> | Real-time review for GitHub pull requests across five Go services: live comments and presence over Redis pub/sub and WebSockets, diffs cached in S3, analysis jobs on Lambda. | Go · PostgreSQL · Redis · AWS |
| **[StockSimX](https://github.com/Rugved7/StockSimX-)** | A multithreaded exchange simulator: concurrent traders feed per-symbol order books matched by price-time priority with partial fills. | Java 17 |

### Tools I reach for

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=go%2Cjava%2Cpy%2Cts%2Cbash%2Cpostgres%2Credis%2Cmongodb%2Ckafka%2Cdocker%2Ckubernetes%2Caws%2Cnginx%2Clinux%2Cgithubactions&theme=dark&perline=15">
  <img src="https://skillicons.dev/icons?i=go%2Cjava%2Cpy%2Cts%2Cbash%2Cpostgres%2Credis%2Cmongodb%2Ckafka%2Cdocker%2Ckubernetes%2Caws%2Cnginx%2Clinux%2Cgithubactions&theme=light&perline=15" alt="Go, Java, Python, TypeScript, Bash, PostgreSQL, Redis, MongoDB, Kafka, Docker, Kubernetes, AWS, NGINX, Linux, GitHub Actions" width="100%">
</picture>

### Writing

<!-- WRITING:START -->
- [Why your connection pool is lying to you](https://rugved-batcave.vercel.app/blog/connection-pool-lying) <sub>· Nov 18, 2026</sub>
- [Zero-downtime deploys, actually explained](https://rugved-batcave.vercel.app/blog/zero-downtime-deploys) <sub>· Oct 07, 2026</sub>
- [Rate limiting: token bucket vs sliding window](https://rugved-batcave.vercel.app/blog/rate-limiting-token-bucket) <sub>· Sep 12, 2026</sub>
<!-- WRITING:END -->

### Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Rugved7/Rugved7/output/stats-dark.svg">
  <img src="https://raw.githubusercontent.com/Rugved7/Rugved7/output/stats-light.svg" alt="Contributions, streaks, repositories and most-used languages" width="100%">
</picture>

<sub>Stats and posts refresh daily via <a href=".github/workflows/profile.yml">a small GitHub Action</a>, generated from the GitHub API and my site's RSS feed.</sub>
