import { Component, type ErrorInfo, type ReactNode } from "react";
import { useTranslation } from "react-i18next";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

function ErrorFallback({ onRetry }: { onRetry: () => void }) {
  const { t } = useTranslation("onboarding");
  return (
    <div className="rounded-lg border border-destructive/50 bg-destructive/10 p-6 text-center space-y-3">
      <p className="font-medium text-destructive">{t("error.title")}</p>
      <p className="text-sm text-muted-foreground">{t("error.description")}</p>
      <button
        type="button"
        onClick={onRetry}
        className="text-sm underline text-primary hover:text-primary/80"
      >
        {t("error.retry")}
      </button>
    </div>
  );
}

export class OnboardingErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("[OnboardingErrorBoundary]", error, info);
  }

  handleRetry = () => {
    this.setState({ hasError: false });
  };

  render() {
    if (this.state.hasError) {
      return <ErrorFallback onRetry={this.handleRetry} />;
    }
    return this.props.children;
  }
}
