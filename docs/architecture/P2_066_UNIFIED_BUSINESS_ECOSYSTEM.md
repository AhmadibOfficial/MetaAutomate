# P2-066 — MetaAutomate Unified Business Ecosystem

Status: source-only feature and architecture, not a live production automation platform. Date: 2026-11-08.

## Decision

MetaAutomate is one original, industry-extensible business operating ecosystem built on **Intelligence, Creation, Automation**. An owner starts with a problem, produces useful artifacts, grows through approved channels, coordinates work, tests an earning path, and measures verified outcomes. We preserve the dark MetaAutomate navy, blue, gold and silver identity and avoid copying Foundable source, branding, designs, images, claims or its Ted persona.

### Research benchmark

Public Foundable descriptions researched 2026-11-08:
- https://foundable.com/ — one business journey, website, brand, outreach, approvals and payments.
- https://foundable.com/product — integrated build/grow/earn.
- https://foundable.com/integrations — connected work inside external providers.
- https://foundable.com/security — independently isolated builds, per-request business ownership and tested releases.

These are externally described features, NOT private architecture diagrams, proven implementation details, or authorization to copy material.

## Customer experience: six phases, unlimited industries

1. **Discover** — understand customer, objective, constraints, evidence and decision owner.
2. **Build** — unify brand direction, code/websites, graphics, video, documents and rights review.
3. **Grow** — define audience, prepare channel-aware drafts, apply consent, evaluate reach and responses.
4. **Operate** — tasks, calendars, inventory, CRM, people, bounded workflows and human approval.
5. **Earn** — offers, commerce proposals, merchant choices and cost/revenue evidence (provider-owned transactions).
6. **Measure** — source-grounded baselines, outcomes, audit, error analysis and next improvements.

Industry packs supply vocabulary, risks, controls, connectors and forms, not a fixed industry enum or a separate application. Sensitive sectors require their own expert/legal acceptance. Existing cross-sector design contracts remain authority until a separately approved migration.

## Architectural components, future state

    Web / Mobile Web / Future Native App
                     |
    Identity Gateway, Business Context, Tenant Membership
                     |
    Business Mission API + Versioned Project Context
                     |
    Planning and Capability Registry
                     |
    Human Approval + Policy Engine + Budget and Risk Gates
                     |
    Governed Orchestrator + Queue + Worker Sandboxes
                     |
    Connector Gateway (approved scopes only)
       |          |          |           |
    Creative   CRM/Growth  Commerce   IT/Operations
                     |
    Evidence, Audit, Metrics and Outcome Verification
                     |
    Isolated Tenant Data, Object Storage, Secrets, Recovery

This diagram describes services to engineer, not currently running production components.

## Functional bounded contexts

| Service | Role | Protection |
| --- | --- | --- |
| Identity & Organization | MFA/OIDC, membership and roles | Server-side per-object authz plus database tenant policies |
| Mission & Brand | Project, customer, objective, brand versions | No implicit trust in user-supplied business IDs |
| Intelligence & Planning | Model/rules proposals, evaluations and retrieval | Prompt and model privacy, grounding, uncertainty, sandbox |
| Creation Studio | Code, media, website assets, rights and provenance | Content licensing and signed, isolated build jobs |
| Website/App Builder | Per-build isolated environment, immutable output, preview and rollback | SAST/DAST, dependency pinning, no production credentials |
| Growth & CRM | Leads, campaigns, approvals, consent, suppression and channel adapters | Lawful contact, scoped tokens, rate limits, revocation |
| Commerce & Finance | Offer/pricing, checkout provider references and reconciliation | Verified merchant provider per country, no card-data storage |
| Workflow/Agents | Bounded tasks, human stops, retries, idempotency, compensation | Deny-default policy, per-action authority, audit receipts |
| Integrations | Approved OAuth/connectors and data maps | Tenant-scoped encrypted token vault and per-connector gates |
| Results & Evidence | Reliable baselines, source freshness, action receipts and measurement | Append-only audit identifiers, honest attribution limits |
| Administration | Team management, localization, data controls and limits | Data residency, accessibility, privacy and legal review |

## Proposed persistent data model (not created by this PR)

Organizations, organization_members, identity_sessions, role_bindings,
business_missions, mission_versions, brand_profiles, artifact_versions,
build_runs, deployment_previews, asset_rights, workflow_definitions,
workflow_runs, work_items, approval_requests, policy_decisions, connector_grants,
connector_revocations, contacts, lead_sources, consent_receipts, suppression_events,
offers, pricing_experiments, payment_provider_references, transaction_reconciliation,
financial_evidence, outcome_baselines, evidence_events, audit_events, export_receipts.

Every tenant-owned record must use a server-derived organization ID, stable ID, revision, source actor, timestamp, scoped permissions and audit. PostgreSQL row-level security and independent application-level checks require negative cross-tenant verification. No browser checkbox can authorize a production action. Sensitive files need isolated private storage, signed short-lived downloads, malware screening, retention/deletion rules and encrypted backups.

## Future action admission

    RECEIVED
      CONTEXT_VERIFIED
      PLAN_DRAFTED
      ARTIFACT_PREPARED
      AWAITING_NAMED_HUMAN_REVIEW
      POLICY_ADMITTED
      ACTION_QUEUED
      ACTION_EXECUTED
      RECEIPT_CAPTURED
      OUTCOME_UNDER_REVIEW
      VERIFIED / FAILED / CANCELED

Before execution: authenticated organization and exact resource, explicit permissions, verified consent, purpose and data class, domain risk, provider restrictions, valid reviewer signature, budget/quota, idempotency key, time window, rate limits and audit. Rejection is the default. Agents cannot grant themselves authority. No silent outreach, funds movement, account changes, bookings, publishing or infrastructure writes.

## P2-066A delivered here

- Browser-local, deterministic Business Mission at /ecosystem/.
- Six working phases: Discover, Build, Grow, Operate, Earn, Measure.
- A real standalone HTML website draft download with user-entered content escaped, fixed color whitelist, no scripts or external resources.
- An editable brand concept, existing /creative/ image/video access, and project links.
- Outreach text export requiring explicit review acknowledgment; no sending.
- Operational four-check review with no external action.
- User-entered price/cost/acquisition scenario yielding illustrative per-sale contribution. Not verified profit, accounting or payment processing.
- JSON evidence export using contracts/ecosystem/v1/business-mission-export.schema.json, with all production/action/inference flags false.
- Command Center (/command/) includes a direct Business Mission entry and navigation link.
- No cookies, session storage, remote HTTP requests, credentials, uploads, payments, account creation or background jobs.

Existing public /workspace/, /creative/, /engage/, /intelligence-lab/ and /automation/ code remains unchanged.

## Engineering milestones

P2-066B: founder and independent accessibility/security/browser review at desktop, tablet and 320–390px mobile.
P2-067: tenant-safe project APIs, real IdP/MFA, artifacts and audit, private staging.
P2-068: isolated website/app code build jobs, preview domain, signed artifacts, secure publication/rollback.
P2-069: media licensing and rights-aware image/video production integrated into missions.
P2-070: CRM and consent-aware outreach integrations with channel-by-channel authorization.
P2-071: jurisdiction-gated merchant onboarding and financial reconciliation; no unsupported Stripe assumption.
P2-072: governed agents with stopped/approved/retry states and real evidence receipts.
P2-073: multilingual enterprise features, domain packs, regional data residency and sovereign deployments.

## NO-GO boundaries

- PR #139 Command Center remains draft; P2-066 is stacked on it and is not deployed.
- Foundation F01–F03 historically 3/9 verified; F04–F09 and independent app security remain open.
- Draft PR #138 AI security controls are not silently merged; all real AI/deployment data access must await independent approval.
- No Render changes, live customer services, outreach, pricing plans, fake merchant accounts, domain purchases, uploads, billing, cloud credentials, background automation or data migration.
- Static source/browser tests are necessary but not proof of actual multi-tenant/AI operator readiness.
- Owner consent is required before any future production deployment. External customers remain out of scope until founder verifies the interface and independent acceptance is complete.

The north star is operational usefulness with evidence, not a promise that an arbitrary prompt creates a verified, profitable business.
