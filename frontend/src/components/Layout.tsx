import { Link, Outlet, useNavigate } from "react-router-dom";

export default function Layout() {
  const navigate = useNavigate();

  function logout() {
    localStorage.removeItem("token");
    navigate("/login");
  }

  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <nav
        style={{
          background: "#2d3748",
          color: "#fff",
          padding: "0 24px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          height: 56,
        }}
      >
        <Link to="/" style={{ fontWeight: 700, fontSize: 18, color: "#fff" }}>
          Site Constructor
        </Link>
        <div style={{ display: "flex", gap: 20, alignItems: "center" }}>
          <Link to="/sites" style={{ color: "#90cdf4", fontSize: 14 }}>
            My Sites
          </Link>
          <Link to="/new" style={{ color: "#90cdf4", fontSize: 14 }}>
            + Deployment
          </Link>
          <button
            onClick={logout}
            style={{
              background: "transparent",
              color: "#fc8181",
              border: "1px solid #fc8181",
              padding: "4px 12px",
              borderRadius: 6,
              fontSize: 13,
            }}
          >
            Logout
          </button>
        </div>
      </nav>
      <main style={{ flex: 1, padding: 32, maxWidth: 960, width: "100%", margin: "0 auto" }}>
        <Outlet />
      </main>
    </div>
  );
}
