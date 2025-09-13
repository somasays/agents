# Agent Alignment Recommendations

**Date:** 2025-09-11  
**Purpose:** Align Claude agents with Market Regime Analysis PoC architecture

---

## Document Structure (Now Organized)

### Project Documents (Required Reading for Agents)
```
docs/project-docs/
├── PRD.md                      # PoC requirements & validation criteria  
└── agno-developer-guide.md     # Technical patterns & guidelines
```

### Architecture Documents (Reference Materials)
```
docs/architecture/
├── architecture-poc.md         # Streamlined PoC architecture
├── coding-standards.md         # Python/Agno coding standards
├── tech-stack.md              # Technology decisions & rationale
└── source-tree.md             # Project organization
```

## Key Alignment Needs

### 1. PoC-Specific Context
Both agents need to understand this is a **2-week PoC focused on Agno validation**, not production development.

**Current Issue**: Agents have production-level quality expectations  
**PoC Reality**: Balance quality with rapid validation timeline

### 2. Technology Stack Alignment
**PoC Stack**: Agno + Streamlit + PostgreSQL (direct integration)  
**Agent Assumptions**: Generic tech stacks, complex multi-service architectures

**Required Updates**:
- Reference specific Agno patterns
- Understand Streamlit direct integration (no FastAPI)
- Focus on PostgreSQL-specific database patterns
- Include PoC-specific tool integrations (FRED, YFinance, DuckDuckGo)

### 3. Quality Standards Calibration
**PoC Balance**: Working code over perfect code  
**Agent Defaults**: Production-level quality gates

**Calibration Needed**:
- Test coverage: 60-80% (not 95%)  
- Error handling: Graceful degradation (not bulletproof)
- Performance: < 10s response (relaxed for PoC)
- Documentation: Inline comments minimal unless complex

## Specific Agent Updates Needed

### Principal Engineer Agent Updates

#### Document References Section
```markdown
## Required Document Review (PoC Context)

Before any architectural decisions:

1. **MANDATORY: Read docs/project-docs/PRD.md**
   - Understand Agno validation requirements
   - Know PoC success criteria
   - Recognize 2-week timeline constraints

2. **MANDATORY: Read docs/project-docs/agno-developer-guide.md**
   - Follow established Agno patterns
   - Understand tech stack decisions
   - Know PoC-specific quality standards

3. **Reference: docs/architecture/architecture-poc.md**
   - Streamlined architecture approach
   - Direct Streamlit integration patterns
   - Minimal complexity principles
```

#### Quality Gates (PoC-Calibrated)
```markdown
### PoC Quality Gates (Relaxed Standards)

**Pre-Implementation:**
- [ ] Agno patterns verified against agno-developer-guide.md
- [ ] PoC timeline feasibility confirmed (2-week scope)
- [ ] Direct integration approach validated (no FastAPI complexity)

**Pre-Merge (PoC-Appropriate):**
- [ ] Basic tests passing (pytest)
- [ ] Code follows Agno patterns
- [ ] Streamlit integration functional
- [ ] Tool integrations (FRED/YFinance/DuckDuckGo) working
- [ ] Memory/Storage validation criteria met
- [ ] **NOT REQUIRED**: Production-level error handling
- [ ] **NOT REQUIRED**: Advanced performance optimization
- [ ] **NOT REQUIRED**: Complex caching mechanisms
```

#### Architecture Review Focus
```markdown
### PoC Architecture Review Priorities

1. **Agno Framework Validation**
   - Memory persistence patterns correct
   - Reasoning chain transparency working
   - Tool coordination following Agno conventions
   - Streaming implementation using native Agno features

2. **PoC-Specific Concerns**
   - Streamlit direct integration (not API-based)
   - PostgreSQL schema minimal but sufficient
   - Tool integration patterns match PRD requirements
   - Deep dive reasoning exploration functional

3. **Complexity Prevention**
   - ❌ Reject FastAPI introduction
   - ❌ Reject complex microservice patterns
   - ❌ Reject production-scale caching
   - ❌ Reject advanced authentication systems
```

### Software Engineer Agent Updates

#### Document Review Protocol
```markdown
## Phase 0: Document Review (MANDATORY for PoC)

Before ANY research or implementation:

```bash
# MANDATORY: Review ALL PoC documentation
cat docs/project-docs/PRD.md                     # PoC validation requirements
cat docs/project-docs/agno-developer-guide.md    # Agno patterns & standards

# Reference architecture materials
cat docs/architecture/architecture-poc.md        # Streamlined PoC architecture
cat docs/architecture/coding-standards.md        # Python/Agno standards
cat docs/architecture/tech-stack.md             # Technology decisions
cat docs/architecture/source-tree.md            # Project structure
```

**Required Understanding:**
- This is a 2-week Agno validation PoC
- Focus: Memory, Storage, Reasoning, Streaming validation
- Tech stack: Agno + Streamlit + PostgreSQL (direct integration)
- Quality: Working code over perfect code
- Timeline: Rapid iteration over production polish
```

#### Research Standards (PoC-Focused)
```markdown
### PoC Research Requirements

**Before Custom Development, Evaluate:**
- [ ] **Agno Built-ins**: Does Agno framework provide this?
- [ ] **Streamlit Native**: Does Streamlit have built-in support?
- [ ] **PostgreSQL Standard**: Is this standard PostgreSQL functionality?
- [ ] **Tool Integration**: Do FRED/YFinance/DuckDuckGo APIs provide this?

**PoC Research Scope:**
- Prefer framework native capabilities
- Avoid complex third-party integrations
- Focus on proven patterns from agno-developer-guide.md
- Balance research depth with 2-week timeline

**NOT Required for PoC:**
- Exhaustive library comparisons
- Production scalability analysis  
- Complex security evaluations
- Advanced performance benchmarking
```

#### Implementation Standards (PoC-Calibrated)
```markdown
### PoC Implementation Standards

**TDD Approach (PoC-Appropriate):**
- Write basic tests for core functionality
- Focus on integration testing over unit testing
- Test tool integrations with mock responses
- Validate Agno memory/reasoning features

**Quality Thresholds (PoC-Balanced):**
- Code coverage: 60-80% (focus on critical paths)
- Response time: < 10 seconds for complex analysis
- Tool success rate: > 80% (account for API issues)
- Memory accuracy: > 90% for PoC validation

**Technology Constraints:**
- MUST use Agno framework patterns
- MUST integrate directly with Streamlit (no FastAPI)
- MUST use PostgreSQL for persistence
- MUST implement FRED/YFinance/DuckDuckGo tools
```

## Recommended Agent File Updates

### 1. Principal Engineer (.claude/agents/principal-engineer.md)

**Add PoC Context Section:**
```markdown
## PoC-Specific Guidelines (Market Regime Analysis Agent)

This project is a **2-week Agno framework validation PoC**. Architectural decisions must balance quality with rapid validation timeline.

### Required Reading
- docs/project-docs/PRD.md (PoC validation requirements)
- docs/project-docs/agno-developer-guide.md (Agno patterns)
- docs/architecture/architecture-poc.md (streamlined architecture)

### PoC Quality Gates (Relaxed)
- Focus on Agno validation over production polish
- Streamlit direct integration (no FastAPI complexity)
- PostgreSQL minimal schema sufficient for PoC
- Tool integrations functional with basic error handling
- Memory/Reasoning validation criteria met per PRD.md

### Architecture Constraints
- MUST follow Agno framework patterns
- MUST use direct Streamlit integration
- MUST NOT introduce production complexity
- MUST validate Memory, Storage, Reasoning, Streaming per PRD.md
```

### 2. Software Engineer (.claude/agents/software-engineer.md)

**Update Document Review Phase:**
```markdown
### Phase 0: PoC Document Review (MANDATORY)

```bash
# Read PoC requirements and constraints
cat docs/project-docs/PRD.md
cat docs/project-docs/agno-developer-guide.md
cat docs/architecture/architecture-poc.md
```

**Document Review Template:**
```markdown
## 📚 PoC Document Review Completed

### PRD.md Analysis (PoC Validation Focus)
- **Agno Validation Requirements**: [Memory, Storage, Reasoning, Streaming]
- **Success Criteria**: [PoC-specific metrics, not production]
- **Timeline Constraints**: [2-week validation timeline]

### agno-developer-guide.md Analysis
- **Agno Patterns**: [Framework-specific implementation patterns]
- **Tech Stack**: [Agno + Streamlit + PostgreSQL direct integration]
- **Quality Standards**: [PoC-balanced quality thresholds]

### Architecture Constraints
- **Direct Integration**: Streamlit ↔ Agno (no FastAPI)
- **Minimal Schema**: PostgreSQL tables sufficient for validation
- **Tool Focus**: FRED + YFinance + DuckDuckGo integrations

**Status**: PoC context understood - proceeding with Agno-focused implementation
```
```

## Implementation Priority

### Immediate Updates Needed
1. **Add PoC context sections** to both agent files
2. **Reference new document locations** (docs/project-docs/)
3. **Calibrate quality expectations** for 2-week timeline
4. **Emphasize Agno patterns** over generic approaches

### Key Behavior Changes
- **Principal Engineer**: Focus on Agno validation over production architecture
- **Software Engineer**: Follow agno-developer-guide.md patterns explicitly
- **Both**: Understand this is PoC validation, not production development

## Validation Approach

After updating agent files:
1. Test agents on typical PoC development scenarios
2. Verify they reference correct documents
3. Confirm quality expectations are PoC-appropriate
4. Ensure Agno framework patterns are prioritized

---

**Next Steps**: Update agent definitions with PoC-specific context and document references, then validate with typical development scenarios.