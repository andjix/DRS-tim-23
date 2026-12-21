// Error body the Engine returns for every failed request.
export type ApiErrorBody = {
  error: string
  // Message for each wrong form field (validation, taken email).
  details?: Record<string, string>
  // Login only: attempts before the block (401) and seconds until the block ends (429).
  attempts_left?: number
  retry_after?: number
}
