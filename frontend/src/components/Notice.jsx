// Inline success or error message. Pass onClose to show a dismiss link.
export default function Notice({ notice, onClose }) {
  if (!notice) return null;
  const tone = notice.type === "ok" ? "border-ink text-ink" : "border-danger text-danger";

  return (
    <div role="status" className={`flex items-start justify-between gap-4 border-l-2 bg-surface px-4 py-3 text-sm ${tone}`}>
      <span>{notice.text}</span>
      {onClose && (
        <button type="button" onClick={onClose} className="shrink-0 underline underline-offset-4 hover:opacity-70">
          Close
        </button>
      )}
    </div>
  );
}
