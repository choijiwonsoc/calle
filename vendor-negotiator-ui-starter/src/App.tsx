import { Routes, Route } from "react-router-dom";
import { AppBar } from "./components/AppBar";
import DashboardPage from "./pages/DashboardPage";
import PropertiesPage from "./pages/PropertiesPage";
import VendorsPage from "./pages/VendorsPage";

export default function App() {
  return (
    <div className="min-h-screen">
      <AppBar />
      <Routes>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/properties" element={<PropertiesPage />} />
        <Route path="/vendors" element={<VendorsPage />} />
      </Routes>
    </div>
  );
}
