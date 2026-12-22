# ARCH — web-ui module

## Coupling

- **[ARCH-NO-UI-LEAKAGE-ACROSS-LAYERS] No UI leakage across layers** — Presentation concerns for domain values (icons, colors, labels, style classes) live only in the UI layer or the consuming component, domain and runtime-neutral helpers stay free of them, and components and pages reference no transport DTO type.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
