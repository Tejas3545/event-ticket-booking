// Date, money and form helpers shared by the pages.

// The API sends naive UTC timestamps (no "Z"); treat them as UTC before displaying.
export function parseServerDate(value) {
  const hasZone = /([zZ]|[+-]\d{2}:\d{2})$/.test(value);
  return new Date(hasZone ? value : `${value}Z`);
}

export const formatDateTime = (value) =>
  parseServerDate(value).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });

export const hasStarted = (value) => parseServerDate(value) <= new Date();

export const formatMoney = (amount) => `$${Number(amount).toFixed(2)}`;

// For <input type="datetime-local">: shows the server UTC time in the user's local zone.
export function toLocalInput(value) {
  const date = parseServerDate(value);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

// Converts a datetime-local value (user's local zone) to an ISO string the API accepts.
export const fromLocalInput = (value) => new Date(value).toISOString();

export const inputClass =
  "w-full border border-line bg-surface px-3 py-2.5 text-sm text-ink placeholder:text-muted " +
  "focus:border-ink focus:outline-none";

export const primaryButtonClass =
  "inline-flex items-center justify-center bg-ink px-5 py-2.5 text-sm text-surface " +
  "transition-opacity hover:opacity-80 disabled:cursor-not-allowed disabled:opacity-35";

export const ghostButtonClass =
  "inline-flex items-center justify-center border border-line bg-surface px-4 py-2.5 text-sm " +
  "text-ink hover:border-ink disabled:cursor-not-allowed disabled:opacity-35";

export const linkButtonClass =
  "text-sm text-ink underline underline-offset-4 hover:opacity-70 disabled:opacity-35";

export const dangerLinkClass =
  "text-sm text-danger underline underline-offset-4 hover:opacity-70";
