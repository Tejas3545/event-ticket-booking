import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import Notice from "../components/Notice";
import { dangerLinkClass, formatDateTime, formatMoney, hasStarted } from "../utils";

export default function MyBookings() {
  const [bookings, setBookings] = useState(null);
  const [notice, setNotice] = useState(null);

  const load = useCallback(async () => {
    try {
      setBookings(await api("/api/bookings/me"));
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleCancel(bookingId) {
    if (!window.confirm("Cancel this booking? The tickets go back to the event.")) return;
    try {
      await api(`/api/bookings/${bookingId}/cancel`, { method: "POST" });
      setNotice({ type: "ok", text: "Booking cancelled." });
      await load();
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  return (
    <section className="space-y-8">
      <div className="space-y-2">
        <h1 className="font-serif text-3xl text-ink sm:text-4xl">My bookings</h1>
        <p className="text-sm text-muted">Your tickets and their status.</p>
      </div>

      <Notice notice={notice} onClose={() => setNotice(null)} />

      {bookings === null ? (
        <p className="text-sm text-muted">Loading bookings...</p>
      ) : bookings.length === 0 ? (
        <p className="border border-line bg-surface p-10 text-center text-sm text-muted">
          You have no bookings yet.
        </p>
      ) : (
        <ul className="divide-y divide-line border border-line bg-surface">
          {bookings.map((booking) => {
            const cancellable = booking.status === "confirmed" && !hasStarted(booking.event.event_datetime);
            return (
              <li key={booking.id} className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
                <div className="min-w-0 space-y-1">
                  <h3 className="font-serif text-lg text-ink">{booking.event.name}</h3>
                  <p className="text-sm text-muted">
                    {booking.event.venue} · {formatDateTime(booking.event.event_datetime)}
                  </p>
                  <p className="text-sm text-ink">
                    {booking.tickets} ticket(s) · {formatMoney(booking.total_price)} · booked{" "}
                    {formatDateTime(booking.booked_at)}
                  </p>
                  <p className="text-xs uppercase tracking-wider text-muted">{booking.status}</p>
                </div>

                {cancellable && (
                  <button type="button" onClick={() => handleCancel(booking.id)} className={`shrink-0 ${dangerLinkClass}`}>
                    Cancel booking
                  </button>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
