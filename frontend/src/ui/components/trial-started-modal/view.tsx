import { useTranslation } from "react-i18next";
import { Modal } from "@/component-registry";
import type { TrialStartedModalModel } from "./model";

export function TrialStartedModalView({ model }: { model: TrialStartedModalModel }) {
  const { t } = useTranslation("billing");
  const { isOpen, trialEnd, close } = model;

  const formattedDate = trialEnd
    ? new Date(trialEnd + "T12:00:00").toLocaleDateString(undefined, {
        day: "numeric",
        month: "long",
        year: "numeric",
      })
    : "";

  return (
    <Modal open={isOpen} onClose={close} title={t("trialStartedModal.title")}>
      <p className="text-sm text-on-surface-variant">
        {t("trialStartedModal.description", { date: formattedDate })}
      </p>
      <div className="flex items-center justify-end pt-4">
        <button
          onClick={close}
          className="px-4 py-2 rounded-lg text-sm font-medium bg-primary text-on-primary transition-colors"
        >
          {t("trialStartedModal.confirm")}
        </button>
      </div>
    </Modal>
  );
}
