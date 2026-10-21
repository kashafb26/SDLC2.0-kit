// Domain errors (STD-ERR-01): callers catch these, never raw HTTP errors.
export class DomainError extends Error {
  constructor(public readonly code: string, message: string, public readonly cause?: unknown) { super(message) }
}
export class NotFoundError extends DomainError {}
export class ValidationError extends DomainError {}
export class UpstreamError extends DomainError {}
