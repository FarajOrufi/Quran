import React from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App.jsx";
import { TreePage } from "./TreePage.jsx";
import { MotionProvider } from "./MotionPreference.jsx";
import "./styles.css";
import "./journey.css";
import "./name-layout.css";
import "./scenes.css";
import "./tree.css";

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <MotionProvider>
      {window.location.pathname.replace(/\/$/, "") === "/tree" ? (
        <TreePage />
      ) : (
        <App />
      )}
    </MotionProvider>
  </React.StrictMode>,
);
