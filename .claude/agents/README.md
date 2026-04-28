# Multi-Agent Configuration System

## Overview

This directory contains the configuration files for the Market Regime Analysis Agent PoC's multi-agent development workflow. The configurations ensure strict enforcement of the GitHub-centric development process and prevent workflow violations.

## Agent Configurations

### Software Engineer (software-engineer.md)
- **Role**: All code implementation, TDD development, research, and planning
- **Responsibilities**:
  - Implementation plan creation and research
  - TDD-based code development (NON-NEGOTIABLE)
  - Tool integration (FRED/YFinance/DuckDuckGo)
  - Agno framework integration
  - Quality assurance and testing

### Principal Engineer (principal-engineer.md)
- **Role**: Architectural oversight, plan review, quality gates, workflow enforcement
- **Responsibilities**:
  - Implementation plan review and approval
  - Code review and quality assurance
  - Technology choice validation
  - Workflow compliance enforcement
  - Final approval authority

## Workflow Enforcement Rules

### Strict Delegation Requirements

**DELEGATE TO SOFTWARE ENGINEER FOR:**
- Creating/modifying Python files (.py)
- Writing tests or test fixtures
- Running pytest or build commands
- Installing dependencies with poetry
- Database configuration and migrations
- Agent logic and tool implementation
- Application code editing
- Configuration file creation/modification
- ANY technical implementation task
- Using Edit, Write, MultiEdit, NotebookEdit for code

**DELEGATE TO PRINCIPAL ENGINEER FOR:**
- Making architectural decisions
- Reviewing implementation plans
- Approving technology choices
- Creating ADRs (Architecture Decision Records)
- Conducting code reviews
- Making design pattern decisions
- Evaluating framework choices
- Assessing technical risks

### Violation Consequences
- Any direct implementation without delegation corrupts the PoC workflow
- Breaking delegation rules invalidates the entire development process
- Workflow violations MUST be corrected immediately through proper delegation

## Workflow Process

### Phase 0: Ticket Refinement
1. PE reviews `needs-refinement` tickets
2. PE refines requirements against PoC documentation
3. PE marks as `ready-for-implementation`

### Phase 1: Issue Assignment
1. SWE picks up `ready-for-implementation` tickets only
2. SWE conducts comprehensive research
3. SWE creates implementation plan

### Phase 2: Plan Review & Approval
1. PE reviews implementation plan
2. Up to 3 rounds of refinement feedback
3. PE provides "PLAN APPROVED ✅" or prescriptive solution

### Phase 3: Implementation
1. SWE implements only after PE approval
2. SWE follows TDD methodology (tests first)
3. SWE ensures all quality gates pass

### Phase 4: Code Review
1. PE reviews PR against approved plan
2. PE verifies TDD compliance
3. PE ensures all acceptance criteria met

### Phase 5: Merge & Closure
1. PE merges approved PR
2. PE closes GitHub issue
3. SWE creates PoC closure report

## Quality Gates

### Non-Negotiable Requirements
- **TDD Compliance**: Tests written first for all features
- **Documentation Review**: All PoC documents reviewed before work
- **Plan Approval**: No implementation without explicit PE approval
- **Test Coverage**: Minimum 60% (80% for Agno agent core)
- **Response Time**: < 10 seconds for complex analysis
- **GitHub Coordination**: All decisions documented in issues/PRs

### PoC-Specific Standards
- **Working Code Over Perfect Code**: Balance quality with 2-week timeline
- **Agno-First Approach**: Prioritize framework capabilities
- **Direct Integration**: Streamlit ↔ Agno (no FastAPI complexity)
- **Minimal Schema**: PostgreSQL sufficient for validation
- **Tool Integration**: FRED/YFinance/DuckDuckGo functional

## Usage Instructions

### For Software Engineer Tasks
```python
Task(subagent_type="software-engineer", message="Implement feature according to approved plan")
```

### For Principal Engineer Tasks
```python
Task(subagent_type="principal-engineer", message="Review implementation plan and provide approval")
```

## Configuration Files

- `software-engineer.md`: Software Engineer subagent configuration
- `principal-engineer.md`: Principal Engineer subagent configuration
- `README.md`: This overview document

## Compliance Validation

Both agent configurations include self-check questions that must be answered before any action:

1. **Am I about to write/modify code?** → STOP! Delegate to SWE
2. **Am I making architectural decisions?** → STOP! Delegate to PE
3. **Is there a `ready-for-implementation` ticket?** → Only work on approved tickets
4. **Have I reviewed ALL PoC documentation?** → PRD.md, agno-developer-guide.md, architecture-poc.md
5. **Do I have explicit PE approval?** → "PLAN APPROVED ✅" required
6. **Am I following TDD?** → Tests must be written first

These configurations ensure the PoC workflow cannot be violated and that all development follows the proper GitHub-centric process.