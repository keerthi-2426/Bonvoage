import { Component } from "react";

class ErrorBoundary extends Component {

  constructor(props) {
    super(props);
    this.state = { error: null, info: null };
  }

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error, info) {
    console.error("App crashed:", error, info);
    this.setState({ info });
  }

  render() {
    if (this.state.error) {
      return (
        <div style={{
          padding: "24px",
          fontFamily: "monospace",
          whiteSpace: "pre-wrap",
          background: "#fff0f0",
          color: "#900",
          minHeight: "100vh"
        }}>
          <h2>Something crashed while rendering this page</h2>
          <p><strong>{String(this.state.error.message || this.state.error)}</strong></p>
          <p>{this.state.error.stack}</p>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;