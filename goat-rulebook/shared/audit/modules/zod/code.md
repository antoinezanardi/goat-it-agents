# CODE — zod module

## Error handling

- **[CODE-VALIDATION-ERRORS-PROPAGATE] Validation errors propagate** — No error handler wraps schema parsing unless the caller can recover, every non-throwing parse result is branched on success before its data is read, and any configured rule enforcing this is at error level over all production source and cannot be bypassed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: project: @decision
