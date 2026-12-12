import { useEffect, useState } from "react";
import { api } from "../api";
import EventCard from "../components/EventCard";
import Notice from "../components/Notice";
import { formatMoney, fromLocalInput, inputClass, linkButtonClass } from "../utils";

const EMPTY_FILTERS = {
  name: "",
  venue: "",
  category: "",
  min_price: "",
  max_price: "",
  date_from: "",
  date_to: "",
};

// Converts non-empty filter fields into query-string params for /api/events/search.
function buildQuery(filters) {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value === "") continue;
    const isDate = key === "date_from" || key === "date_to";
    params.set(key, isDate ? fromLocalInput(value) : value);
  }
  return params.toString();
}

export default function Dashboard() {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState(null);
  const [reloadKey, setReloadKey] = useState(0);

  // Re-query shortly after the last filter change, and after each booking.
  useEffect(() => {
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        setEvents(await api(`/api/events/search?${buildQuery(filters)}`));
      } catch (err) {
        setNotice({ type: "error", text: err.message });
      } finally {
        setLoading(false);
      }
    }, 250);
    return () => clearTimeout(timer);
  }, [filters, reloadKey]);

  const setFilter = (field) => (e) => setFilters({ ...filters, [field]: e.target.value });

  async function handleBook(eventId, tickets) {
    try {
      const booking = await api(`/api/events/${eventId}/book`, { method: "POST", body: { tickets } });
      setNotice({
        type: "ok",
        text: `Booked ${booking.tickets} ticket(s) for ${booking.event.name}. Total ${formatMoney(booking.total_price)}.`,
      });
      setReloadKey((key) => key + 1);
    } catch (err) {
      setNotice({ type: "error", text: err.message });
    }
  }

  return (
    <section className="space-y-8">
      <div className="space-y-2">
        <h1 className="font-serif text-3xl text-ink sm:text-4xl">Upcoming events</h1>
        <p className="text-sm text-muted">Choose an event, pick the number of tickets, and book.</p>
      </div>

      <form onSubmit={(e) => e.preventDefault()} className="grid gap-4 border-y border-line py-6 sm:grid-cols-2 lg:grid-cols-4">
        <input className={inputClass} placeholder="Event name" aria-label="Event name" value={filters.name} onChange={setFilter("name")} />
        <input className={inputClass} placeholder="Venue" aria-label="Venue" value={filters.venue} onChange={setFilter("venue")} />
        <select className={inputClass} aria-label="Category" value={filters.category} onChange={setFilter("category")}>
          <option value="">All categories</option>
          <option value="concert">Concert</option>
          <option value="conference">Conference</option>
          <option value="sports">Sports</option>
          <option value="theatre">Theatre</option>
        </select>
        <div className="grid grid-cols-2 gap-2">
          <input type="number" min={0} className={inputClass} placeholder="Min price" aria-label="Minimum price" value={filters.min_price} onChange={setFilter("min_price")} />
          <input type="number" min={0} className={inputClass} placeholder="Max price" aria-label="Maximum price" value={filters.max_price} onChange={setFilter("max_price")} />
        </div>
        <label className="space-y-1.5 text-xs text-muted">
          <span className="block">From</span>
          <input type="datetime-local" className={inputClass} value={filters.date_from} onChange={setFilter("date_from")} />
        </label>
        <label className="space-y-1.5 text-xs text-muted">
          <span className="block">To</span>
          <input type="datetime-local" className={inputClass} value={filters.date_to} onChange={setFilter("date_to")} />
        </label>
        <div className="flex items-end sm:col-span-2 lg:col-span-2 lg:justify-end">
          <button type="button" className={linkButtonClass} onClick={() => setFilters(EMPTY_FILTERS)}>
            Clear filters
          </button>
        </div>
      </form>

      <Notice notice={notice} onClose={() => setNotice(null)} />

      {loading ? (
        <p className="text-sm text-muted">Loading events...</p>
      ) : events.length === 0 ? (
        <p className="border border-line bg-surface p-10 text-center text-sm text-muted">
          No upcoming events match these filters.
        </p>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard key={event.id} event={event} onBook={handleBook} />
          ))}
        </div>
      )}
    </section>
  );
}
