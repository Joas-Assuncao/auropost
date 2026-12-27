import { useTranslation } from 'react-i18next';
import { Modal } from '@/component-registry';
import type { TrialLimitModalModel } from './model';

export function TrialLimitModalView({ model }: { model: TrialLimitModalModel }) {
  const { t } = useTranslation('billing');
  const { isOpen, isPending, isCreatingPortal, paymentFailed, close, confirmEndTrial, openBillingPortal } = model;

  if (paymentFailed) {
    return (
      <Modal open={isOpen} onClose={close} title={t('trialLimitModal.paymentFailedTitle')}>
        <p className="text-sm text-on-surface-variant">{t('trialLimitModal.paymentFailedDescription')}</p>
        <div className="flex items-center justify-end gap-3 pt-4">
          <button
            onClick={close}
            className="px-4 py-2 rounded-lg text-sm border border-outline-variant text-on-surface-variant hover:bg-surface-container-high transition-colors"
          >
            {t('trialLimitModal.cancel')}
          </button>
          <button
            onClick={openBillingPortal}
            disabled={isCreatingPortal}
            className="px-4 py-2 rounded-lg text-sm font-medium bg-primary text-on-primary disabled:opacity-50 transition-colors"
          >
            {isCreatingPortal ? t('trialLimitModal.loading') : t('trialLimitModal.managePayment')}
          </button>
        </div>
      </Modal>
    );
  }

  return (
    <Modal open={isOpen} onClose={close} title={t('trialLimitModal.title')}>
      <p className="text-sm text-on-surface-variant">{t('trialLimitModal.description')}</p>
      <div className="flex items-center justify-end gap-3 pt-4">
        <button
          onClick={close}
          disabled={isPending}
          className="px-4 py-2 rounded-lg text-sm border border-outline-variant text-on-surface-variant hover:bg-surface-container-high transition-colors disabled:opacity-50"
        >
          {t('trialLimitModal.cancel')}
        </button>
        <button
          onClick={confirmEndTrial}
          disabled={isPending}
          className="px-4 py-2 rounded-lg text-sm font-medium bg-primary text-on-primary disabled:opacity-50 transition-colors"
        >
          {isPending ? t('trialLimitModal.loading') : t('trialLimitModal.confirm')}
        </button>
      </div>
    </Modal>
  );
}
