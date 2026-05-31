import { useState, FormEvent } from "react";
import { useNavigate, Link } from "react-router-dom";
import { register, login } from "../api/auth";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ slug: "", name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function set(field: keyof typeof form) {
    return (e: React.ChangeEvent<HTMLInputElement>) =>
      setForm((f) => ({ ...f, [field]: e.target.value }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(form);
      const token = await login(form.email, form.password);
      localStorage.setItem("token", token.access_token);
      navigate("/");
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Registration failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", minHeight: "100vh" }}>
      <div className="card" style={{ width: 400 }}>
        <h1 style={{ marginBottom: 24, fontSize: 22, fontWeight: 700 }}>Create account</h1>
        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500 }}>Slug (your subdomain prefix)</label>
            <input
              value={form.slug}
              onChange={set("slug")}
              placeholder="my-site"
              pattern="[a-z0-9][a-z0-9\-]{0,61}[a-z0-9]?"
              required
              style={{ marginTop: 4 }}
            />
            <p style={{ fontSize: 12, color: "#718096", marginTop: 3 }}>
              Lowercase letters, numbers, hyphens only
            </p>
          </div>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500 }}>Display name</label>
            <input value={form.name} onChange={set("name")} required style={{ marginTop: 4 }} />
          </div>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500 }}>Email</label>
            <input type="email" value={form.email} onChange={set("email")} required style={{ marginTop: 4 }} />
          </div>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500 }}>Password</label>
            <input type="password" value={form.password} onChange={set("password")} minLength={8} required style={{ marginTop: 4 }} />
          </div>
          {error && <p className="error-msg">{error}</p>}
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? "Creating…" : "Create account"}
          </button>
          <p style={{ fontSize: 13, textAlign: "center", color: "#718096" }}>
            Already have an account?{" "}
            <Link to="/login" style={{ color: "#3182ce" }}>Sign in</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
