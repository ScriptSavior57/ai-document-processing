# Contributing

Thanks for your interest in contributing to this project. Please follow these guidelines to help maintain a healthy collaboration flow.

1. Fork the repository and create a feature branch from `develop`:

   - Branch naming: `MDC-<ticketID>/short-description` or `feature/short-description`

2. Write tests for new features or bug fixes. Backend uses `pytest` and frontend uses existing unit/lint rules.

3. Follow code style:

   - Python: `black`, `ruff`, `isort`
   - TypeScript: ESLint + Prettier

4. Commit messages:

   - Use concise messages and reference issue IDs when possible.

5. Create a Pull Request against `develop` and request reviewers. Include a description of the change, testing steps, and screenshots if applicable.

6. CI must pass before merge. Address review comments and re-request review.

7. For substantial changes (infrastructure, security, data schema), open an RFC issue first to discuss design.

If you need help, open an issue and tag the maintainers.
