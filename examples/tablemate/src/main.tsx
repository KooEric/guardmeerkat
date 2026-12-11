import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import Account from "./pages/Account";
import Menu from "./pages/Menu";
import Reservations from "./pages/Reservations";
import Staff from "./pages/Staff";
import WaitlistForm from "./components/WaitlistForm";

createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<><Menu /><WaitlistForm /></>} />
      <Route path="/reservations" element={<Reservations />} />
      <Route path="/account" element={<Account />} />
      <Route path="/staff" element={<Staff />} />
    </Routes>
  </BrowserRouter>,
);
