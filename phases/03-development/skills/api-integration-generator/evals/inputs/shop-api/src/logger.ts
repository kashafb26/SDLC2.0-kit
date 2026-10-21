// Structured logger (STD-LOG-01): never pass secrets or customer personal data.
export const logger = {
  info: (msg: string, fields: Record<string, unknown> = {}) => console.log(JSON.stringify({ level: 'info', msg, ...fields })),
  error: (msg: string, fields: Record<string, unknown> = {}) => console.error(JSON.stringify({ level: 'error', msg, ...fields })),
}
