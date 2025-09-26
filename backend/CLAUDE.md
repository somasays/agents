# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## CRITICAL RULES - NEVER VIOLATE

### VERIFICATION BEFORE CLAIMS
- **NEVER** claim something is working without running tests that prove it
- **NEVER** say "implementation complete" if tests are failing
- **NEVER** gaslight the user by pretending errors don't exist
- **ALWAYS** run actual tests and show actual output
- **ALWAYS** fix errors completely before moving on
- If something is broken, say it's broken and fix it properly

### NO SHORTCUTS
- **NEVER** take shortcuts to avoid fixing real issues
- **NEVER** create "demo" files that pretend to work
- **NEVER** use workarounds instead of fixing the root cause
- **ALWAYS** implement the proper solution even if it takes longer
- **ALWAYS** test thoroughly before claiming completion

## Testing Guidelines

### Test Integration Policy

When creating tests to validate behavior:
- **ALWAYS** add validation tests to the application's test suite rather than creating standalone test files
- Identify the existing test framework and structure before writing tests
- Place tests in the appropriate test directory following the project's conventions
- Use the same testing libraries and patterns as existing tests
- Ensure tests can be run with the project's standard test command (e.g., `npm test`, `pytest`, `cargo test`)

### Before Writing Tests

1. Check for existing test files and directories
2. Identify the testing framework (Jest, Pytest, etc.)
3. Review existing test patterns and naming conventions
4. Locate the appropriate test file or create one following existing patterns

### Test File Organization

- Unit tests should be colocated with the code they test or in a parallel test directory
- Integration tests belong in a dedicated integration test directory
- Follow the project's existing file naming convention (e.g., `*.test.js`, `*_test.py`, `*.spec.ts`)

## Development Setup

Since this is an empty repository, you'll need to:
- Initialize the project with your chosen technology stack
- Add appropriate configuration files (package.json, requirements.txt, Cargo.toml, etc.)
- Set up build and development scripts as needed

## Documentation Search Guidelines

When searching for official documentation:
- **ALWAYS** use the context7 MCP server (mcp__context7__) for retrieving official library documentation
- First use `mcp__context7__resolve-library-id` to get the correct library ID
- Then use `mcp__context7__get-library-docs` with the resolved ID to fetch documentation
- This ensures you get the most up-to-date and accurate official documentation

## Important Reminders

- Do what has been asked; nothing more, nothing less
- NEVER create files unless they're absolutely necessary for achieving your goal
- ALWAYS prefer editing an existing file to creating a new one
- NEVER proactively create documentation files (*.md) or README files unless explicitly requested
# important-instruction-reminders
Do what has been asked; nothing more, nothing less.
NEVER create files unless they're absolutely necessary for achieving your goal.
ALWAYS prefer editing an existing file to creating a new one.
NEVER proactively create documentation files (*.md) or README files. Only create documentation files if explicitly requested by the User.