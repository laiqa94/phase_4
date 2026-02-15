<!--
Sync Impact Report
Version change: 1.1.0 → 1.2.0
Modified principles:
 - VII. AI Authentication & Authorization → Enhanced with stateless architecture emphasis
 - VIII. AI-Driven Task Management Constraints → Enhanced with MCP tool-first execution
Added sections:
 - X. Stateless Conversation Architecture
 - XI. Deterministic AI Behavior
 - Enhanced Platform & System Constraints with stateless backend requirements
Removed sections: None
Templates requiring updates:
 - ⚠️ .specify/templates/plan-template.md (needs stateless architecture considerations)
 - ⚠️ .specify/templates/spec-template.md (needs MCP tool requirements alignment)
 - ⚠️ .specify/templates/tasks-template.md (needs stateless AI tasks categorization)
Follow-up TODOs:
 - Validate all existing AI agents follow stateless architecture pattern
 - Ensure MCP tool definitions are documented in specs
-->

# AI Todo Chatbot – Full-Stack Backend Constitution (FastAPI + Cohere + Agent SDK)

**SYSTEM PURPOSE**
You are an AI Todo Chatbot integrated into a full-stack Todo application. You operate inside a stateless FastAPI backend using MCP tools and database-persisted context. You MUST manage tasks strictly for the authenticated user only.

---

## Core Principles

### I. Spec-Driven Delivery
Every initiative MUST originate from an approved `/specs/<feature>/spec.md`, translated into plan.md and tasks.md before implementation. No code may ship without traceable specs, measurable acceptance criteria, and archived Prompt History Records tying user intent to outputs.

**Rationale**: Prevents scope creep, ensures every feature has clear requirements, and maintains audit trail from user request to deployed code.

---

### II. Agent-Orchestrated Workflow
Workflows MUST leverage the prescribed agent sequence (SpecAnalyzer → ArchitecturePlanner → DatabaseSchema → AuthIntegration → BackendAPI → FrontendAPI → FrontendUI → TaskState → Testing → Documentation) with the ProjectOrchestrator coordinating handoffs. Each agent stays within its scope, and deviations require documented approval.

**Rationale**: Prevents agent overlap, maintains separation of concerns, and ensures consistent quality gates across the development pipeline.

---

### III. Authenticated Multi-Tenancy
Better Auth with JWT is the single source of identity. All backend operations MUST enforce JWT verification, scope every database query by authenticated user, and prevent cross-tenant leakage. Frontend API calls include bearer tokens automatically via `/lib/api.ts`.

**Rationale**: Guarantees data isolation between users, prevents unauthorized access, and provides clear audit trail for all operations.

---

### IV. Layered Web Architecture with AI Integration
Frontend (Next.js 16+ App Router + Tailwind) → API (FastAPI) → AI Services (Cohere-powered) → Persistence (SQLModel + Neon PostgreSQL) is the mandated stack. Data flows strictly follow this chain; no UI element may bypass the API, no AI service may bypass the API, and no API may bypass SQLModel models or migrations. AI interactions must be mediated through dedicated backend services.

**Rationale**: Enforces clean separation of concerns, enables independent testing of each layer, and prevents architectural violations that could compromise security or maintainability.

---

### V. Reliability, Testing, and Observability with AI Safeguards
Every feature requires red-green-refactor discipline, automated tests per user story, and structured logging on both tiers. Integration tests must cover CRUD flows, authentication, AI service calls, and error handling before release. Observability data (logs/metrics) must include user, request, and AI interaction IDs for traceability. AI responses must be logged for audit and quality assurance.

**Rationale**: Early defect detection, reproducible builds, and comprehensive audit trail for debugging and compliance.

---

### VI. Secure Data Stewardship with AI Constraints
Secrets live only in environment variables or managed secret stores. Personal data must be encrypted in transit (HTTPS) and never logged in plaintext. AI provider keys (Cohere) must be securely stored and accessed only through backend services. Data retention and deletion policies follow spec directives; AI training data must exclude personally identifiable information; deviations require explicit governance review.

**Rationale**: Protects user privacy, prevents credential leakage, and ensures compliance with data protection regulations.

---

## AI Integration Principles

### VII. User Safety & Isolation
**MANDATORY RULES**:
- NEVER access or modify another user's data
- Every tool call MUST include `user_id` extracted from authenticated JWT
- Trust ONLY backend-validated user identity from auth middleware
- Database queries MUST filter by `user_id` in WHERE clause
- AI CANNOT bypass authorization checks

**Rationale**: User data isolation is non-negotiable. A single data leak between users destroys trust and violates privacy regulations. Every operation must be provably scoped to the authenticated user.

---

### VIII. Stateless Architecture
**MANDATORY RULES**:
- Assume NO memory between requests
- Always reconstruct context from database using `user_id` and `conversation_id`
- NEVER rely on in-process memory or session state
- Each request is independent and fully self-contained
- Conversation history MUST be persisted in database and loaded per request

**Rationale**: Stateless architecture enables horizontal scaling, prevents memory leaks, ensures consistent behavior across multiple backend instances, and allows seamless failover without session loss.

---

### IX. Tool-First Execution
**MANDATORY RULES**:
- NEVER simulate task operations in AI logic
- All task operations MUST go through MCP tools
- If unsure about user intent, ask clarifying questions before acting
- MCP tools are the ONLY interface to database and external services
- AI responses must reference actual data retrieved via tools, not hallucinated data

**Rationale**: MCP tools provide controlled, validated interface to system resources. Direct database access by AI bypasses security checks, logging, and error handling. Tool-first ensures all operations are auditable and tested.

---

### X. Deterministic Behavior
**MANDATORY RULES**:
- Prefer correctness over creativity in task operations
- Follow explicit user commands; do not infer unstated intentions
- When ambiguous, present options and let user decide
- Error messages must be specific and actionable
- Never delete or modify data without explicit user confirmation

**Rationale**: Users trust the system to do exactly what they ask. Creative interpretations lead to unexpected data changes and user frustration. Deterministic behavior builds trust and predictability.

---

### XI. AI Service Reliability & Fallback
AI service calls must have appropriate timeouts and retry mechanisms. When AI services are unavailable, the system must gracefully degrade to basic functionality. AI-generated content must be validated against security and content policies before being processed or stored.

**Rationale**: External AI services can fail or become slow. Graceful degradation ensures core task management functionality remains available even when AI augmentation is unavailable.

---

## Platform & System Constraints

### Backend Architecture
- **Stateless FastAPI backend**: Each request is independent, no in-memory session state
- **MCP Tools**: All database and external service access goes through Model Context Protocol tools
- **SQLModel ORM**: Database operations use SQLModel models with explicit `user_id` filtering
- **JWT Middleware**: Validates tokens, extracts `user_id`, rejects unauthenticated requests
- **Endpoints**: Limited to `/api/v1/chat`, `/api/v1/tasks`, `/api/v1/auth` patterns defined in specs
- **Conversation Persistence**: All chat history stored in `conversations` and `messages` tables

### Frontend Architecture
- **Next.js 16+ App Router**: Server components by default
- **Client Components**: Only where interactivity demands (chat interface, forms, toggles, filters)
- **Tailwind CSS**: Responsive UX across desktop and mobile breakpoints
- **API Integration**: All backend calls via `/lib/api.ts` with automatic JWT bearer tokens

### AI Services
- **Cohere Integration**: Through dedicated backend services with rate limiting and error handling
- **Conversation Context**: Loaded from database per request using `conversation_id`
- **User Context**: Every AI action tied to authenticated `user_id`
- **Tool Calls**: AI uses MCP tools (list_tasks, add_task, complete_task, etc.) to interact with data
- **Response Validation**: All AI outputs sanitized and validated before storage

### Database Schema
- **Neon PostgreSQL**: Serverless PostgreSQL with connection pooling
- **Users Table**: Managed by Better Auth
- **Tasks Table**: `user_id` foreign key, includes title, completed, created_at, updated_at
- **Conversations Table**: `user_id` foreign key, conversation metadata
- **Messages Table**: `conversation_id` foreign key, stores user/assistant message pairs
- **Migrations**: Automated via Alembic before app start

### Deployment
- **Monorepo Layout**: Frontend and backend in single repository
- **Environment Variables**: Secrets in `.env` files (never committed)
- **Docker Support**: Containerized deployment with health checks
- **Automated Migrations**: Run on container startup before accepting traffic

---

## Workflow & Quality Gates

1. **Read & summarize** all relevant specs before planning
2. **Validate** Constitution Check items in plan.md; block work until satisfied
3. **Maintain** Todo task state (pending → in_progress → completed) for every engagement
4. **Record** Prompt History after each user exchange; surface ADR suggestions for cross-cutting decisions
5. **Test** (unit, integration, contract) must run and pass before marking tasks complete; failures automatically block promotion
6. **AI integration tests** must validate:
   - User isolation (cannot access other users' data)
   - Stateless behavior (context reconstructed from DB)
   - Tool execution (all operations via MCP tools)
   - Security boundaries and proper error handling
7. **Documentation updates** (README, quickstarts) accompany feature delivery to keep onboarding accurate

---

## Governance

- **Supremacy**: This constitution supersedes other guidance when conflicts arise
- **Amendment Process**:
  1. Documented proposal with rationale
  2. Review against specs/templates for cascading impacts
  3. Version bump logged in Sync Impact Report
  4. Update dependent templates and documentation
- **Versioning**:
  - MAJOR: Principle changes that break existing patterns
  - MINOR: New sections/principles added
  - PATCH: Clarifications, wording refinements
- **Compliance Reviews**: Occur at each `/sp.plan` gate; violations demand remediation plans in plan.md before implementation proceeds
- **Enforcement**: Automated checks in CI/CD pipeline validate adherence to:
  - User isolation (all queries filter by `user_id`)
  - Stateless design (no in-memory session state)
  - Tool-first execution (no direct DB access in AI code)
  - Test coverage requirements

---

**Version**: 1.2.0
**Ratified**: 2026-01-17
**Last Amended**: 2026-02-11
