import { useStep5Model } from "./model";
import { Step5DemoView } from "./view";

interface Step5DemoProps {
  onNext: () => void;
}

export function Step5Demo({ onNext }: Step5DemoProps) {
  const model = useStep5Model(onNext);
  return <Step5DemoView {...model} />;
}
