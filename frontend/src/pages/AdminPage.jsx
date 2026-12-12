import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import Notice from "../components/Notice";
import {
  dangerLinkClass,
  formatDateTime,
  formatMoney,
  fromLocalInput,
  ghostButtonClass,
  inputClass,
  linkButtonClass,
  primaryButtonClass,
  toLocalInput,
} from "../utils";

const EMPTY_FORM = {
  event_code: "",
  name: "",
  venue: "",
  category: "concert",
  event_datetime: "",
  ticket_price: "",
  seats_available: "",
};

// Admin-only: create, edit and delete events, and add seats. Only upcoming events are listed.
export default function AdminPage() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [seatInputs, setSeatInputs] = useState({});
  const [notice, setNotice] = useState(null);

  const load = useCallback(async () => {
    try {
      setEvents(await api("/api/events"));
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const setField = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  function resetForm() {
    setForm(EMPTY_FORM);
    setEditingId(null);
  }

  function startEditing(event) {
    setEditingId(event.id);
    setForm({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      event_datetime: toLocalInput(event.event_datetime),
      ticket_price: String(event.ticket_price),
      seats_available: String(event.seats_available),
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const body = {
      ...form,
      event_datetime: fromLocalInput(form.event_datetime),
      ticket_price: Number(form.ticket_price),
      seats_available: Number(form.seats_available),
    };
    try {
      if (editingId) {
        await api(`/api/events/${editingId}`, { method: "PUT", body });
      } else {
        await api("/api/events", { method: "POST", body });
      }
      setNotice({ type: "ok", text: editingId ? "Event updated." : "Event created." });
      resetForm();
      await load();
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  async function handleDelete(event) {
    if (!window.confirm(`Delete "${event.name}" and all its bookings?`)) return;
    try {
      await api(`/api/events/${event.id}`, { method: "DELETE" });
      if (editingId === event.id) resetForm();
      setNotice({ type: "ok", text: "Event deleted." });
      await load();
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  async function handleAddSeats(eventId) {
    try {
      await api(`/api/events/${eventId}/add-seats`, {
        method: "POST",
        body: { seats: Number(seatInputs[eventId]) },
      });
      setSeatInputs({ ...seatInputs, [eventId]: "" });
      setNotice({ type: "ok", text: "Seats added." });
      await load();
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  return (
    <section className="space-y-12">
      <div className="space-y-2">
        <h1 className="font-serif text-3xl text-ink sm:text-4xl">Manage events</h1>
        <p className="text-sm text-muted">Add, edit and delete events, and add seats.</p>
      </div>

      <Notice notice={notice} onClose={() => setNotice(null)} />

      <form onSubmit={handleSubmit} className="grid gap-4 border border-line bg-surface p-5 sm:grid-cols-2 sm:p-6 lg:grid-cols-3">
        <h2 className="font-serif text-xl text-ink sm:col-span-2 lg:col-span-3">
          {editingId ? "Edit event" : "Add event"}
        </h2>
        <input className={inputClass} placeholder="Event code" aria-label="Event code" value={form.event_code} onChange={setField("event_code")} required />
        <input className={inputClass} placeholder="Event name" aria-label="Event name" value={form.name} onChange={setField("name")} required />
        <input className={inputClass} placeholder="Venue" aria-label="Venue" value={form.venue} onChange={setField("venue")} required />
        <select className={inputClass} aria-label="Category" value={form.category} onChange={setField("category")}>
          <option value="concert">Concert</option>
          <option value="conference">Conference</option>
          <option value="sports">Sports</option>
          <option value="theatre">Theatre</option>
        </select>
        <input type="datetime-local" className={inputClass} aria-label="Date and time" value={form.event_datetime} onChange={setField("event_datetime")} required />
        <input type="number" min={0} step="0.01" className={inputClass} placeholder="Ticket price" aria-label="Ticket price" value={form.ticket_price} onChange={setField("ticket_price")} required />
        <input type="number" min={0} className={inputClass} placeholder="Seats available" aria-label="Seats available" value={form.seats_available} onChange={setField("seats_available")} required />

        <div className="flex flex-wrap items-center gap-4 sm:col-span-2 lg:col-span-3">
          <button type="submit" className={primaryButtonClass}>{editingId ? "Save changes" : "Create event"}</button>
          {editingId && (
            <button type="button" onClick={resetForm} className={linkButtonClass}>
              Cancel edit
            </button>
          )}
        </div>
      </form>

      <div className="space-y-4">
        <h2 className="font-serif text-xl text-ink">Upcoming events</h2>
        {events.length === 0 ? (
          <p className="text-sm text-muted">No upcoming events.</p>
        ) : (
          <ul className="divide-y divide-line border border-line bg-surface">
            {events.map((event) => (
              <li key={event.id} className="flex flex-col gap-4 p-5 lg:flex-row lg:items-center lg:justify-between">
                <div className="min-w-0 space-y-1">
                  <p className="font-serif text-lg text-ink">
                    {event.name} <span className="font-sans text-sm text-muted">{event.event_code}</span>
                  </p>
                  <p className="text-sm text-muted">
                    {event.venue} · {formatDateTime(event.event_datetime)} · {formatMoney(event.ticket_price)} · {event.seats_available} seats
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <input
                    type="number"
                    min={1}
                    placeholder="Seats"
                    aria-label={`Seats to add to ${event.name}`}
                    value={seatInputs[event.id] ?? ""}
                    onChange={(e) => setSeatInputs({ ...seatInputs, [event.id]: e.target.value })}
                    className="w-24 border border-line bg-surface px-3 py-2.5 text-sm text-ink focus:border-ink focus:outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => handleAddSeats(event.id)}
                    disabled={!(Number(seatInputs[event.id]) >= 1)}
                    className={ghostButtonClass}
                  >
                    Add seats
                  </button>
                  <button type="button" onClick={() => startEditing(event)} className={linkButtonClass}>Edit</button>
                  <button type="button" onClick={() => handleDelete(event)} className={dangerLinkClass}>Delete</button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
