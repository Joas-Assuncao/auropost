import type { IOnboardingStatus } from "@entities/onboarding.entity";
import { httpClient } from "@services/http-client";

export const onboardingService = {
  getStatus,
};

async function getStatus(): Promise<IOnboardingStatus> {
  const { data } = await httpClient.get<IOnboardingStatus>("/onboarding/status");
  return data;
}
