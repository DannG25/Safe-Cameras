import { useState, useContext } from "react";
import { Outlet } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import Header from "./components/Header.jsx";
import { ThemeContext } from "./theme/ThemeWrapper";

function App() {
  const { darkMode, toggleDarkMode } = useContext(ThemeContext);
  const [isCollapsed, setIsCollapsed] = useState(false);

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      <Navbar
        darkMode={darkMode}
        isCollapsed={isCollapsed}
        onToggle={() => setIsCollapsed(!isCollapsed)}
      />
      <Header
        darkMode={darkMode}
        toggleDarkMode={toggleDarkMode}
        isCollapsed={isCollapsed}
      />
      <div
        style={{
          marginLeft: isCollapsed ? 72 : 240,
          width: "100%",
          paddingTop: "64px",
          transition: "margin-left 0.3s ease",
        }}
      >
        <Outlet />
      </div>
    </div>
  );
}

export default App;
