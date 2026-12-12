import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { linkButtonClass } from "../utils";

const linkClass = ({ isActive }) =>
  `text-sm ${isActive ? "text-ink underline underline-offset-4" : "text-muted hover:text-ink"}`;

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const close = () => setOpen(false);

  function handleLogout() {
    close();
    logout();
    navigate("/login");
  }

  const links = user
    ? [
        { to: "/", label: "Events", end: true },
        { to: "/bookings", label: "My Bookings" },
        ...(user.is_admin ? [{ to: "/admin", label: "Admin" }] : []),
      ]
    : [
        { to: "/login", label: "Log in" },
        { to: "/register", label: "Sign up" },
      ];

  return (
    <header className="relative border-b border-line bg-paper">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4 sm:px-6">
        <NavLink to="/" onClick={close} className="font-serif text-xl text-ink">
          Event Tickets
        </NavLink>

        <button
          type="button"
          onClick={() => setOpen((value) => !value)}
          aria-expanded={open}
          aria-controls="main-nav"
          className="text-sm text-ink underline underline-offset-4 md:hidden"
        >
          {open ? "Close" : "Menu"}
        </button>

        <nav
          id="main-nav"
          className={`${
            open ? "flex" : "hidden"
          } absolute inset-x-0 top-full z-10 flex-col gap-4 border-b border-line bg-paper px-4 py-5 md:static md:flex md:flex-row md:items-center md:gap-6 md:border-0 md:bg-transparent md:p-0`}
        >
          {links.map((link) => (
            <NavLink key={link.to} to={link.to} end={link.end} onClick={close} className={linkClass}>
              {link.label}
            </NavLink>
          ))}
          {user && (
            <>
              <span className="text-sm text-muted md:ml-2">{user.name}</span>
              <button type="button" onClick={handleLogout} className={linkButtonClass}>
                Log out
              </button>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
