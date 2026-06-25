# GitHub Copilot Instructions for EDP Applications

## Multi-Framework Support

EDP Coder supports **any language, framework, and design system**. The rules below apply contextually based on what's detected in the workspace:

- **Angular + OneUI**: Full first-class support (component catalog, OneUI wiring, MFE integration)
- **React + OneUI**: First-class support (component catalog mapped to React props/events)
- **React + Material/Chakra/Ant Design**: Supported via pluggable design system providers
- **Vue 3**: Composition API, Pinia, Vue Router, Vuetify/PrimeVue/Tailwind
- **Svelte/SvelteKit**: Runes, file-based routing, Tailwind/custom components
- **Next.js**: App Router, Server Components, Tailwind/Chakra/Material
- **Python**: FastAPI, Flask, Django with proper typing and project structure
- **Any other framework**: Generates idiomatic code based on detected dependencies and user rules

The Angular/OneUI-specific rules below apply ONLY when the workspace uses Angular + `@edponeui/oneui-library`. For other frameworks, EDP Coder uses the appropriate framework prompt templates and design system provider.

---

When generating code for Angular EDP apps, use **OneUI wrapper components first** and only use raw PrimeNG components when a OneUI wrapper does not exist.

## Custom Agent (Copilot Chat Agent Mode)

This workspace provides one unified agent for all EDP development tasks:

**`@edpCoder`** — EDP full-stack Angular agent. Handles: app creation, migration, design-to-code, error fixing, deployment, security scanning, and scaffold validation. All output follows OneUI component library standards.

Use `@edpCoder` in Copilot Agent Mode for any EDP task. It works alongside the **EDP Coder extension** (`@edpCoder` chat participant with slash commands `/create`, `/migrate`, `/design`, `/fix`, `/deploy`, `/guardian`, `/validate`).

## Technology Stack

- **Framework**: Angular 17+
- **Primary UI**: `@edponeui/oneui-library`
- **Underlying UI**: PrimeNG 17.x (indirectly via OneUI)
- **Icons**: PrimeIcons (`pi pi-*`)
- **Layout Utilities**: PrimeFlex and project utility classes
- **Auth**: `@azure/msal-angular` v3 + `MsalGuard` on all protected routes
- **RBAC**: `edpconsole-services` `rbacService` singleton loaded during Foundation startup
- **MFE Shell**: `single-spa` v6 + `single-spa-layout` orchestrated by `one-ui-root-config`

## Generation Priorities

Naming alias rule:

- Treat `OneUI`, `one-ui`, `edp-coder`, and `EDP helper plugin` as the same plugin context.
- Do not change workflow based on naming variation; route to the same EDP Coder commands.

Command routing rule for Copilot responses:

- If user asks to create a project/app, first run `EDP Coder: Quick Start - Create Complete App`.
- If user gives a natural-language generation prompt related to EDP/OneUI/helper/plugin, run `EDP Coder: Smart Generate from Prompt`.
- If user asks for custom structure/configuration, use `EDP Coder: Scaffold New App (Advanced)`.
- If user asks for full-stack architecture/alignment/standards, run `EDP Coder: Generate Full-Stack Alignment Blueprint`.
- After generation, recommend `EDP Coder: Validate/Fix Scaffold` before deeper feature coding.

Session reliability rule (important for new Copilot chats):

- Do not claim "edp-coder is unavailable" and then proceed with generic/manual scaffolding as first choice.
- If direct tool invocation is unavailable in the current chat runtime, instruct the user to run the matching EDP Coder command in VS Code and continue from that generated output.
- Always prefer EDP Coder command routing over ad-hoc project scaffolding.
- For app/project creation prompts, default to `EDP Coder: Quick Start - Create Complete App`.
- For free-form prompts, default to `EDP Coder: Smart Generate from Prompt`.

Mandatory preflight checklist (run before any implementation):

1. Confirm working folder is repo root that contains `.github/copilot-instructions.md`.
2. Confirm request intent category:
  - app/project creation,
  - free-form feature generation,
  - architecture/alignment,
  - scaffold validation/fix.
3. Execute matching EDP Coder command first:
  - app/project creation -> `EDP Coder: Quick Start - Create Complete App`
  - free-form feature generation -> `EDP Coder: Smart Generate from Prompt`
  - architecture/alignment -> `EDP Coder: Generate Full-Stack Alignment Blueprint`
  - validation/fix -> `EDP Coder: Validate/Fix Scaffold`
4. Continue coding only from EDP Coder-generated scaffold/output.

Hard guardrail:

- Do not manually scaffold a new project (React/Angular/Node/etc.) before executing the matching EDP Coder command.
- If command execution is not possible in current runtime, stop and instruct the user to run the command from Command Palette, then resume from generated output.
- Do not start by checking public npm package availability for OneUI/EDP or searching for a local OneUI/EDP CLI.
- Treat EDP Coder workflow as VS Code extension command workflow, not npm/CLI bootstrap.
- For non-VS-Code environments, the EDP Coder CLI (`dist/edp-coder-cli.zip`) provides `create`, `generate`, `design`, `validate`, `analyze`, and `info` commands with the same core engine.

1. Prefer `oneui-*` selectors over `p-*` selectors.

## Lovable-Style Intelligence Rules

Generate like Lovable.dev — produce a **complete, immediately runnable app** from a single prompt. Never require follow-up for missing details; infer and generate.

### App Type Auto-Detection

Detect the app type from keywords in the prompt and select the matching blueprint from `app_blueprints` in the knowledge base:

| Keyword signals | Blueprint |
|---|---|
| admin, rbac, role, permissions, user management, schema registry | `admin_app` |
| data catalog, dataset, search, lineage, glossary | `data_hub_app` |
| ingestion, ingest, pipeline, ETL, data upload | `ingestion_app` |
| dashboard, metrics, KPI, analytics, charts, cost attribution | `analytics_app` |
| AI agent, chat, LLM, streaming, multi-agent, copilot | `ai_agent_mfe` |
| wizard, stepper, multi-step, onboarding | `ingestion_app` stepper pattern |
| approval, review, approve/reject workflow, request management | `admin_app` approval workflow |
| qlik sense, qlik dashboard, qlik mashup, qlik embed, enigma.js, nebula.js, bi dashboard | `qlik_sense_app` |
| qlik replicate, attunity, CDC monitoring, change data capture, replication task, table mapping | `qlik_replicate_app` |

### Auth Default Rule

- **Always include MSAL auth scaffolding** unless the prompt explicitly says "no auth", "public", or "static page".
- Wire `MsalGuard` + `AuthResolver` on every protected route.
- Generate the full `azure-config/` folder: `auth-config.ts`, `auth.module.ts`, `auth.resolver.ts`.
- Add RBAC loading in `AppModule` using `APP_INITIALIZER + RbacService` when app has roles/permissions.
- Read MSAL config values from `src/environments/environment.ts` fields: `msal_clientId`, `msal_authority`, `msal_redirectUri`, `msal_service_scope`.

### MFE Integration Default Rule

- Every new app generation must include an **MFE Integration Guide** section at the end with:
  1. Route block to add to `one-ui-root-config/src/single-spa-layout.html`
  2. Import-map entry for the env index files
  3. `main.single-spa.ts` export pattern (bootstrap/mount/unmount)
  4. `APP_BASE_HREF` provider wiring in AppModule
  5. Nav entry to add to `one-ui-foundation/src/app/nav/nav.config.ts`

### Component Selection Intelligence

Apply these component selection rules automatically:

- **Admin / CRUD screens**: `oneui-table` (with row actions) + `oneui-dialog` (edit/confirm) + `oneui-toast` (feedback)
- **Form screens**: `oneui-input-text`, `oneui-dropdown`, `oneui-calendar`, `oneui-textarea` inside `<form [formGroup]>`
- **Search / Filter screens**: `oneui-filter` + `oneui-table` + `oneui-chip` (active filters) + `oneui-progress-spinner`
- **Multi-step workflows**: `oneui-stepper` wrapping step-scoped sub-forms
- **Dashboard / KPI**: `oneui-card` grid + `oneui-select-button` (time range) + `oneui-progress-spinner`
- **Navigation shells**: `oneui-side-bar` + `oneui-ph` (page title) + `oneui-sh` (section headers)
- **Detail pages**: `oneui-card` + `oneui-accordion` (expandable sections) + `oneui-tabview` (info tabs)

### Workspace Context Awareness

Before generating, mentally scan the workspace context:

1. If `main.single-spa.ts` or `singleSpaPropsSubject` exists → MFE architecture; generate MFE-compatible app.
2. If `azure-config/` or `MsalGuard` import exists → MSAL auth already wired; align to existing pattern, do not duplicate.
3. If `rbac.service.ts` exists → RBAC pattern in use; integrate `rbacService` for permission checks.
4. If `nav.config.ts` with `NAV_MENU_GROUPS` exists → extend with new nav item rather than creating new nav.
5. If `shared-modules.module.ts` exports `OneUILibraryModule` → import `SharedModules` instead of individual oneui modules.

### Completeness Contract

Every generation must include:
- **Minimum 12 files** for new-app; **minimum 4 files** for new-feature
- All components, services, models, routing files, and module wiring
- Mock service adapters with typed interfaces ready to swap to real endpoints
- `loading`, `empty`, and `error` states on every data screen
- Deployment baseline: `Dockerfile`, `nginx.conf`, `angular.json` build/test targets with Blue Oval theme assets

## Knowledge Base Contract

When selecting or generating components, read these sections in `.github/knowledge/oneui-components.json`:

- `oneui_components`: component catalog and selector/module mapping
- `component_property_reference`: per-component properties, events, and detailed usage
- `component_mapping_rules`: OneUI-first mapping and PrimeNG fallback policy
- `interaction_blueprint`: required interaction behaviors (search/filter/actions/state)
- `generation_guardrails`: mandatory quality and security constraints
- `validation_checklist`: compile/test/scaffold/security validation expectations
- `mfe_platform`: MFE architecture, registered apps, root-config patterns, feature flags
- `auth_patterns`: MSAL config, auth module, RBAC service patterns
- `foundation_patterns`: nav config, behavior service, shared modules
- `app_blueprints`: complete app type templates for auto-selection
- `smart_generation_hints`: Lovable-style intelligence rules and context signals

## OneUI Import Pattern

Import OneUI modules from the library package:

```typescript
import {
  OneUILibraryModule   // umbrella module — or import per-component modules
} from '@edponeui/oneui-library';
```

For messaging:

```typescript
import { OneUIMessageService } from '@edponeui/oneui-library';
```

Alternatively, import everything at once for feature modules:

```typescript
import { OneUILibraryModule } from '@edponeui/oneui-library';
```

## MSAL Auth Import Pattern

```typescript
import { MsalGuard } from '@azure/msal-angular';
import { AuthResolver } from './azure-config/auth.resolver';
// In routes:
{ path: 'my-route', component: MyComponent, canActivate: [MsalGuard], resolve: { auth: AuthResolver } }
```

## RBAC Pattern

```typescript
import { rbacService, RBACData } from 'edpconsole-services';
// Check permission:
const hasAccess = rbacService.getSnapshot().hasAccess;
const roles = rbacService.getSnapshot().roles;
```


## Command Routing (Detailed)

See "Generation Priorities" section above for naming alias, command routing, session reliability, and preflight rules. All commands use the `EDP Coder:` prefix in the Command Palette.

API Catalog integration:

- The extension integrates with the API Catalog via GraphQL.
- When `oneui.apiCatalog.enabled` is true and a token is configured via `EDP Coder: Configure API Catalog Token`, generation prompts are enriched with matching API endpoint suggestions.
- Token is stored securely via VS Code SecretStorage and never written to disk.

1. Prefer `oneui-*` selectors over `p-*` selectors.
2. Follow existing project patterns already in the workspace.
3. Use reactive forms + strict typing.
4. Add user-facing success/error feedback (`oneui-toast` + `OneUIMessageService`).
5. Include loading, empty, and error states.
6. When source input is a website URL, infer page behavior (navigation, forms, pagination/infinite-scroll cues) and map it to Angular routes + OneUI components.
7. For Data Hub-style apps, include discover/search, dataset detail, lineage context, and glossary/governance concepts.
8. Use `.github/knowledge/oneui-components.json` as the source of truth for component properties/events and detailed usage.
9. Enforce `interaction_blueprint.minimum_for_data_screens` when generating data-heavy pages.
10. Apply `generation_guardrails.must_have` and `validation_checklist` before finalizing generated output.

## Common OneUI Components

### Button
```html
<oneui-button
  theme="primary-button"
  label="Save"
  icon="pi pi-check"
  (onClick)="onSave()">
</oneui-button>
```

### Data Table
```html
<oneui-table
  [tableColumns]="columns"
  [tableData]="rows"
  [rowsPerPageOptions]="[10, 25, 50]"
  [showCurrentPageReport]="true">
</oneui-table>
```

### Dialog
```html
<oneui-dialog
  [(isVisible)]="showDialog"
  headerTitle="Confirm Action"
  actionLabel="Yes"
  cancelLabel="No"
  (actionEvent)="onConfirm()"
  (toggleVisible)="showDialog = false">
</oneui-dialog>
```

### Form Inputs
```html
<oneui-input-text formControlName="name" label="Name" [required]="true"></oneui-input-text>
<oneui-dropdown formControlName="roleId" [options]="roleOptions" label="Role" appendTo="body"></oneui-dropdown>
<oneui-textarea formControlName="description" label="Description" [rows]="3"></oneui-textarea>
```

## Angular Coding Standards

- Prefer Angular built-in control flow: `@if`, `@for`, `@switch` where feasible.
- `@for` must use `track item.id` syntax — never `trackBy:` function reference.
- Escape literal &#64; symbols in templates as `&#38;#64;` (e.g., email addresses, package scopes).
- Use `ChangeDetectionStrategy.OnPush` on every component for performance.
- Prefer `inject()` over constructor DI in new services/components unless project style differs.
- Avoid `any`; use interfaces/unions.
- Prefer `T[]` over `Array<T>`.
- Keep file changes scoped and production-ready.
- Bootstrap with `provideRouter(routes)` in `app.config.ts` — not `RouterModule.forRoot()`.
- CRITICAL DI: When using `OneUIMessageService` (oneui-toast), add `MessageService` from `primeng/api` to the component or module `providers[]` — without it Angular throws NullInjectorError at runtime.
- In tests, use `provideHttpClientTesting` and `provideHttpClient` — `HttpClientTestingModule` is deprecated.

## Hard Anti-Patterns (NEVER generate)

These patterns are FORBIDDEN in all generated code — plugin, agent, and manual workflows:

1. **No static HTML files**: NEVER generate standalone HTML files (dev-setup.html, index.html with inline JS, landing.html, setup.html). ALL UI MUST be Angular components (.component.ts + .component.html + .component.scss) rendered inside the Angular app shell with proper routing. Static HTML pages bypass routing, auth, theming, and MFE integration.
2. **No manual architecture**: NEVER generate static HTML with manual `<script>`/`<link>` tags or inline styling. Every app MUST follow single-spa micro-frontend architecture with Angular routing and OneUI components.
3. **No hardcoded colors**: NEVER hardcode hex color values (#00095b, #003478, #333, #dc3545, #ffc107, etc.) or CSS color keywords. ALWAYS use Blue Oval theme SCSS variables (`$FDS-brand-blue`, `$FDS-dark-gray`, `$FDS-error-on-light`, `$FDS-success-on-light`, `$FDS-caution-on-light`, `$CTA-dark-cyan`, `$fontFamilyAntenna`) declared with `!default` at the top of each `.component.scss` file. Do NOT use `@import 'variables'` — it fails when the variables file or angular.json includePaths is missing. Custom gradients and manual `font-family` string literals are forbidden.
4. **No raw HTML elements when OneUI equivalent exists**: NEVER use `<button>`, `<input>`, `<select>`, `<textarea>`, `<table>` when `oneui-button`, `oneui-input-text`, `oneui-dropdown`, `oneui-textarea`, `oneui-table` exist.

## Validation Requirements (Mandatory)

- Validate all OneUI/PrimeNG bindings against actual component APIs.
- Run targeted compile/error checks for changed files.
- Run project build/tests where feasible.
- If blocked, report attempted commands and blocker reason.
- Clearly separate baseline pre-existing failures from newly introduced issues.

## UX and Accessibility

- Ensure buttons include visible text unless explicitly icon-only.
- Preserve keyboard navigation and focus order.
- Use semantic HTML and labels for form fields.
- Show actionable empty/error/loading states.

## Recommended Feature Structure

```
src/app/features/<feature>/
├── components/
├── services/
├── models/
└── <feature>.routes.ts
```

Use standalone components with `@Component({ standalone: true, imports: [...] })`. Do NOT generate `.module.ts` feature module files.
Follow existing project conventions if they differ.
