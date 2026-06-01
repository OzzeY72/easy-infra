import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import BuilderPage from "./pages/BuilderPage";
import DashboardPage from "./pages/DashboardPage";
import LoginPage from "./pages/LoginPage";
import NewDeploymentPage from "./pages/NewDeploymentPage";
import NewSitePage from "./pages/NewSitePage";
import RegisterPage from "./pages/RegisterPage";
import SitesPage from "./pages/SitesPage";

function RequireAuth({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem("token");
  return token ? <>{children}</> : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route
        path="/builder/:id"
        element={
          <RequireAuth>
            <BuilderPage />
          </RequireAuth>
        }
      />

      <Route
        path="/"
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="new" element={<NewDeploymentPage />} />
        <Route path="sites" element={<SitesPage />} />
        <Route path="sites/new" element={<NewSitePage />} />
      </Route>
    </Routes>
  );
}
