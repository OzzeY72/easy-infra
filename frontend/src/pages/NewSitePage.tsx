import { FormEvent, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { createSite } from "../api/sites";

const BASE_DOMAIN = import.meta.env.VITE_BASE_DOMAIN ?? "example.com";

export default function NewSitePage() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const site = await createSite({ name, slug });
      navigate(`/builder/${site.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Failed to create site");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 480 }}>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>New Site</h1>
      <div className="card">
        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500 }}>Site name</label>
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="My Portfolio"
              required
              style={{ marginTop: 4 }}
            />
          </div>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500 }}>Subdomain slug</label>
            <input
              value={slug}
              onChange={(e) => setSlug(e.target.value)}
              placeholder="my-portfolio"
              pattern="[a-z0-9][a-z0-9\-]{0,61}[a-z0-9]?"
              required
              style={{ marginTop: 4 }}
            />
            <p style={{ fontSize: 12, color: "#718096", marginTop: 3 }}>
              Your site will be published at{" "}
              <strong>{slug || "slug"}.{BASE_DOMAIN}</strong>
            </p>
          </div>
          {error && <p className="error-msg">{error}</p>}
          <div style={{ display: "flex", gap: 12 }}>
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? "Creating…" : "Create & open builder"}
            </button>
            <Link to="/sites">
              <button type="button" className="btn-ghost">Cancel</button>
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
}
