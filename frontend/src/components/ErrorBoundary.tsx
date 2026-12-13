import { Component, type ErrorInfo, type ReactNode } from "react";
import { AlertTriangle } from "lucide-react";

interface Props {
  children: ReactNode;
  fallbackLabel?: string;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

componentDidCatch(error: Error, info: ErrorInfo) {
  console.error("BuyBot render error:", error, info.componentStack);
}

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex flex-col items-center justify-center gap-3 rounded-lg border border-border bg-card p-10 text-center">
          <AlertTriangle className="h-8 w-8 text-destructive" />
          <p className="font-display text-lg font-semibold">
            {this.props.fallbackLabel ?? "Something didn't load correctly"}
          </p>
          <p className="max-w-sm text-sm text-muted-foreground">
            Try refreshing the page. If the problem continues, this section may be temporarily unavailable.
          </p>
          <button
            onClick={() => this.setState({ hasError: false })}
            className="mt-2 rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:opacity-90"
          >
            Try again
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
