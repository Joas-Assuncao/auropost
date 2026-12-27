import { useStep2Model } from "./model";
import { Step2DnaView } from "./view";

interface Step2DnaProps {
  onNext: () => void;
}

export function Step2Dna({ onNext }: Step2DnaProps) {
  const model = useStep2Model(onNext);
  return <Step2DnaView {...model} />;
}
