import { useStep4Model } from "./model";
import { Step4ChannelsView } from "./view";

interface Step4ChannelsProps {
  onNext: () => void;
}

export function Step4Channels({ onNext }: Step4ChannelsProps) {
  const model = useStep4Model(onNext);
  return <Step4ChannelsView {...model} />;
}
