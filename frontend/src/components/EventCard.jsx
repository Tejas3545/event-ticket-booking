import { useState } from "react";
import { formatDateTime, formatMoney, hasStarted, primaryButtonClass } from "../utils";

// One event with its ticket picker. Booking is disabled when sold out or already started.
export default function EventCard({ event, onBook }) {
  const [tickets, setTickets] = useState(1);
  const [busy, setBusy] = useState(false);

  const started = hasStarted(event.event_datetime);
  const soldOut = event.seats_available === 0;
  const invalidCount = !Number.isInteger(tickets) || tickets < 1 || tickets > event.seats_available;
  const bookDisabled = started || soldOut || busy || invalidCount;

  const label = started ? "Event started" : soldOut ? "Sold out" : busy ? "Booking..." : "Book";

  async function handleBook() {
    setBusy(true);
    await onBook(event.id, tickets);
    setBusy(false);
  }

  return (
    <article className="flex flex-col justify-between gap-6 border border-line bg-surface p-5">
      <div className="space-y-2">
        <p className="text-xs uppercase tracking-wider text-muted">
          {event.category} · {event.event_code}
        </p>
        <h3 className="font-serif text-xl leading-snug text-ink">{event.name}</h3>
        <p className="text-sm text-muted">{event.venue}</p>
        <p className="text-sm text-ink">{formatDateTime(event.event_datetime)}</p>
      </div>

      <div className="space-y-4">
        <div className="flex items-baseline justify-between border-t border-line pt-4">
          <p className="font-serif text-2xl text-ink">{formatMoney(event.ticket_price)}</p>
          <p className={`text-sm ${soldOut ? "text-danger" : "text-muted"}`}>
            {soldOut ? "No seats left" : `${event.seats_available} seats left`}
          </p>
        </div>

        <div className="flex gap-2">
          <input
            type="number"
            min={1}
            max={event.seats_available}
            value={tickets}
            onChange={(e) => setTickets(Number(e.target.value))}
            disabled={started || soldOut || busy}
            aria-label="Number of tickets"
            className="w-20 shrink-0 border border-line bg-surface px-3 py-2.5 text-sm text-ink focus:border-ink focus:outline-none disabled:opacity-35"
          />
          <button type="button" onClick={handleBook} disabled={bookDisabled} className={`flex-1 ${primaryButtonClass}`}>
            {label}
          </button>
        </div>
      </div>
    </article>
  );
}
