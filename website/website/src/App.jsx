import { useEffect, useState } from "react";
import SavingsSimulator from "./SavingsSimulator.jsx";
import Technology from "./Technology.jsx";
import Home from "./pages/Home.jsx";
import Solution from "./pages/Solution.jsx";
import Financing from "./pages/Financing.jsx";
import Contact from "./pages/Contact.jsx";
import logo from "./assets/logo.png";
import "./App.css";

const navigation = [["/", "Home"], ["/solution", "Our Solution"], ["/technology", "Technology"], ["/simulator", "Your Savings"], ["/financing", "Financing"], ["/contact", "Contact"]];
const pages = { "/": <Home />, "/solution": <Solution />, "/technology": <Technology />, "/simulator": <SavingsSimulator />, "/financing": <Financing />, "/contact": <Contact /> };
function currentPath() { const path = window.location.hash.replace(/^#/, "").split("?")[0].replace(/\/$/, "") || "/"; return Object.hasOwn(pages, path) ? path : "/"; }

export default function App() {
  const [path, setPath] = useState(currentPath);
  const [open, setOpen] = useState(false);
  useEffect(() => { const update = () => { setPath(currentPath()); setOpen(false); window.scrollTo({ top: 0, behavior: "instant" }); }; window.addEventListener("hashchange", update); return () => window.removeEventListener("hashchange", update); }, []);
  return (
    <>
      <header className="navbar">
        <a href="#/" className="brand" aria-label="RECUPERA Energies home"><img src={logo} alt="RECUPERA Energies" className="brand-logo" /></a>
        <button className="menu-toggle" type="button" aria-label="Toggle navigation" aria-expanded={open} aria-controls="primary-navigation" onClick={() => setOpen(!open)}>☰</button>
        <nav id="primary-navigation" className={open ? "nav-links open" : "nav-links"} aria-label="Main navigation">
          {navigation.map(([url, label]) => <a key={url} href={`#${url}`} className={path === url ? "active" : ""} aria-current={path === url ? "page" : undefined} onClick={() => { setOpen(false); if (path === url) window.scrollTo({ top: 0, behavior: "smooth" }); }}>{label}</a>)}
        </nav>
      </header>
      <main key={path}>{pages[path]}</main>
      <footer><strong>RECUPERA Energies</strong><p>Waste heat recovery for commercial refrigeration.</p><small>© {new Date().getFullYear()} RECUPERA Energies · Concept website</small></footer>
    </>
  );
}
