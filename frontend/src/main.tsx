import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import App from "./App";
import StaffApp from "./StaffApp";
import "./index.css";

const Site = /^\/staff\/?$/.test(location.pathname) ? StaffApp : App;

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <Site />
  </StrictMode>,
);
