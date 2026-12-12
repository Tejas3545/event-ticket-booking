import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { inputClass, primaryButtonClass } from "../utils";

// Login and registration share one form; `mode` picks the fields and the submit action.
export default function AuthPage({ mode }) {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const isLogin = mode === "login";

  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      if (isLogin) {
        await login(form.email, form.password);
      } else {
        await register(form.name, form.email, form.password);
      }
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto w-full max-w-sm">
      <h1 className="font-serif text-3xl text-ink">{isLogin ? "Log in" : "Create account"}</h1>
      <p className="mt-2 text-sm text-muted">
        {isLogin ? "Log in to book and manage your tickets." : "Sign up to start booking events."}
      </p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-5">
        {!isLogin && (
          <label className="block space-y-1.5 text-sm">
            <span>Name</span>
            <input className={inputClass} value={form.name} onChange={update("name")} required />
          </label>
        )}
        <label className="block space-y-1.5 text-sm">
          <span>Email</span>
          <input type="email" className={inputClass} value={form.email} onChange={update("email")} required />
        </label>
        <label className="block space-y-1.5 text-sm">
          <span>Password</span>
          <input
            type="password"
            className={inputClass}
            value={form.password}
            onChange={update("password")}
            minLength={isLogin ? undefined : 6}
            required
          />
          {!isLogin && <span className="block text-xs text-muted">At least 6 characters.</span>}
        </label>

        {error && <p className="text-sm text-danger">{error}</p>}

        <button type="submit" disabled={busy} className={`w-full ${primaryButtonClass}`}>
          {busy ? "Please wait..." : isLogin ? "Log in" : "Sign up"}
        </button>
      </form>

      <p className="mt-8 text-sm text-muted">
        {isLogin ? "No account? " : "Already have an account? "}
        <Link to={isLogin ? "/register" : "/login"} className="text-ink underline underline-offset-4">
          {isLogin ? "Sign up" : "Log in"}
        </Link>
      </p>
    </div>
  );
}
