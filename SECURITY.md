# Security policy

Please report vulnerabilities privately through GitHub: **Security -> Report a vulnerability** on this repository. Do not open a public issue for them.

Running this project:

- Golden trajectories may contain real tool arguments. Review them before committing and scrub anything private.
- Secrets (API keys, DSNs, tokens) belong in environment variables, never in the repository. CodeQL and Dependabot are enabled on this repository.
