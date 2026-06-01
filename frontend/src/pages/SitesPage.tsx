import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listSites, deleteSite, Site } from "../api/sites";

const BASE_DOMAIN = import.meta.env.VITE_BASE_DOMAIN ?? "example.com";

export default function SitesPage() {
  const [sites, setSites] = useState<Site[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load() {
    try {
      setSites(await listSites());
    } catch {
      setError("Failed to load sites");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function handleDelete(site: Site) {
    if (!confirm(`Delete site "${site.name}"?`)) return;
    await deleteSite(site.id);
    load();
  }

  if (loading) return <p style={{ color: "#718096" }}>Loading…</p>;
  if (error) return <p className="error-msg">{error}</p>;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
        <h1 style={{ fontSize: 24, fontWeight: 700 }}>My Sites</h1>
        <Link to="/sites/new">
          <button className="btn-primary">+ New Site</button>
        </Link>
      </div>

      {sites.length === 0 ? (
        <div className="card" style={{ textAlign: "center", color: "#718096", padding: 48 }}>
          <p style={{ fontSize: 16, marginBottom: 16 }}>No sites yet.</p>
          <Link to="/sites/new">
            <button className="btn-primary">Create your first site</button>
          </Link>
        </div>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {sites.map((site) => (
            <div className="card" key={site.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <div style={{ fontWeight: 600, fontSize: 16 }}>{site.name}</div>
                <div style={{ display: "flex", gap: 12, marginTop: 4, alignItems: "center" }}>
                  {site.is_published ? (
                    <a
                      href={`https://${site.slug}.${BASE_DOMAIN}`}
                      target="_blank"
                      rel="noreferrer"
                      style={{ color: "#3182ce", fontSize: 13 }}
                    >
                      {site.slug}.{BASE_DOMAIN}
                    </a>
                  ) : (
                    <span style={{ fontSize: 13, color: "#718096" }}>{site.slug}.{BASE_DOMAIN}</span>
                  )}
                  <span className={`badge badge-${site.is_published ? "running" : "pending"}`}>
                    {site.is_published ? "Published" : "Draft"}
                  </span>
                </div>
              </div>
              <div style={{ display: "flex", gap: 8 }}>
                <Link to={`/builder/${site.id}`}>
                  <button className="btn-primary" style={{ fontSize: 13 }}>Edit</button>
                </Link>
                <button
                  className="btn-danger"
                  style={{ fontSize: 13 }}
                  onClick={() => handleDelete(site)}
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
