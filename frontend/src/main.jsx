import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./styles.css";

class AppErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, message: error?.message || "Unknown frontend error." };
  }

  componentDidCatch(error) {
    // Keep details in console for local debugging.
    // eslint-disable-next-line no-console
    console.error("Frontend runtime error:", error);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          style={{
            minHeight: "100vh",
            display: "grid",
            placeItems: "center",
            color: "#fff",
            padding: "24px",
            textAlign: "center",
          }}
        >
          <div>
            <h1 style={{ marginBottom: "8px" }}>Frontend crashed</h1>
            <p style={{ margin: 0, opacity: 0.85 }}>
              {this.state.message}. Open browser console for details.
            </p>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <AppErrorBoundary>
      <App />
    </AppErrorBoundary>
  </React.StrictMode>
);
